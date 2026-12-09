# Record-to-record links: `#stem` capture refs and a Links cabinet — consolidated report

> **Research query:** How can we make it very easy to reference other record notes in the same album when leaving a note on a record note (for example, when creating or editing it from the capture panel), given a proposal to use `#<record_note_name>` syntax there (since `#<type>` is invalid), with excellent completion when `#` or its `/` alias is typed after a space, and a new Links cabinet on the record card that shows visually distinct inbound and outbound same-album links and defaults to open unless there are many (>10?)? Is this a good idea or would a different approach be better: critique the plan, clearly call out justified requirement adjustments and any other functionality needed for intuitive, reliable, and beautiful record-to-record linking, and end with a recommended solution.

![Infographic of the proposed record-to-record links design: a BUILD verdict backed by 161 existing same-album link mentions, #stem capture that saves a standard wikilink, a two-lane Links cabinet on the record card, trust rules for refusals and hidden mentions, and a three-stage ship plan](record_links_infographic.png)

## Bottom line

**Verdict: BUILD.** All four researchers independently said yes, and the vault proves the demand: the
`sase_blog_zettel` album already holds **161 hand-typed same-album record links** in 66
of 74 records (verified twice: cld's probe and the lead's independent scan agree
exactly — 161 occurrences, 112 distinct directed pairs). Every one was typed as a full
`[[sase_blog_zettel/<stem>|<Title>]]`, and agents hand-maintain inverse "Carries:" lists
on 12 anchor records that an inbound lane makes unnecessary. Eat and podcasts show the
same pattern at small scale ("even better than…", "Inspired by:").

One unanimous, load-bearing [correction to the premise](#explicit-requirement-adjustments): **do not store `#<name>` in the
vault.** `#` is capture spelling only; the stored bytes are always an ordinary titled
wikilink `[[<album>/<stem>|<Title>]]`. Stored hashes would read as Obsidian tags,
collide with `#hide`, break rename handling, backlinks, graph, and track projections,
and fork the link language. All four reports converged on this independently.

A second unanimous finding: **the premise "`#<type>` is invalid here" is only
half-true, and the other half is a trap.** Verified in `bob-cli
src/native/capture_language/completion.rs:2445`: typing `#` on a record item opens the
**task-type** menu (`CompletionContext::TaskType`) — and for `#fi` bob even proposes an
`auto_apply` to `#fix`, which commit then refuses with `record_marker_unsupported`.
Meanwhile any *non-type* `#word` is written **literally** and silently becomes an
Obsidian tag (the vault already has accidental `#research_swarm`, `#fork`, `#ref`,
`#team` tags in record notes; the only intentional tag is `#hide`, 73 uses). Giving `#`
a record meaning removes a broken corner rather than taking anything away — but it is
still a [**capture grammar compatibility change**](#phase-2-record-refs-in-bob-cli-then-mac) (previously-literal interior `#word`
changes meaning), so it ships marked `!` on the release train with a grammar bump
(43 → 44).

## What exists today (verified)

| Fact | Evidence |
| --- | --- |
| Record items refuse trailing configured `#TYPE` (`record_marker_unsupported`); other `#word` is literal; exact `#hide` on a note bullet is allowed | `capture_language/record.rs` (`refuse_record_markers`, `is_exact_hide_tag`); live dry-run probes (cdx, cld, grk independently) |
| `#` on a record item opens the wrong (task-type) menu, with a refused auto-apply | `capture_language/completion.rs:2445` (lead-verified); live `capture-complete` probes (cld, grk) |
| `/` → `#` alias already fires on record items via `capture-rewrite` (`expand_sigil_alias`, alias `hash_menu`); no new alias grammar needed | live probes (cld, grk); glossary Capture Alias |
| `[[` completion is vault-wide and useless here: `[[pho` on an eat update offers `phone.md` and Google Photos notes, zero restaurants | live probe (grk) |
| `record_target` completion already serves album-scoped rows (route, stem, title, status, suggest fields) from a lazy per-invocation album index | `capture_complete/records.rs`, `records/catalog.rs` (cdx, grk, mus) |
| Native backlinks are ~40% noise for this job: walk-line neighbours, the album `[!records]` index, and 5 generated track pages pollute every record's backlinks | live probe on `plan_mode_is_a_gate` (cld); walk-writer code (cdx) |
| The cabinet framework already has everything needed: `{ open_up_to: N }` session-latched defaults, derived no-write cabinets (Prose), fail-open rules, the `-`/`--` ladder | `240wa-plugin-cabinet-model.js` (lead-verified: no `links` kind exists today), `241tc-plugin-cabinet-prose.js`, `docs/cabinets.md` |
| The `n` walker footer on a record reads `Links 3/104` — a real name collision with the new cabinet | `124-links-walker-footer.js:117` + `docs/record-card.md:53` (lead-verified). Note: the "Links" label is shared across note types, not record-specific |
| Hidden notes contract: `#hide` keeps a line "out of every compiled projection of that note, and says how many it left out" | `docs/records.md:1188` (lead-verified) |
| Vault link census: zettel 161/66-of-74; eat 15 (13 legacy self-links); podcasts 2; other five albums 0 | cld + grk independent scans, reconciled by lead |
| All 311 record stems match `[\p{L}\p{N}_-]+` (max 56 chars) — bare `#stem` tokens can always spell them | cld probe |
| `.obsidian/app.json` has `alwaysUpdateLinks: true`, so Obsidian renames rewrite inbound wikilinks | cld probe |

### Reconciled numbers for the threshold

**The ">10" threshold.** cld and grk reported apparently conflicting hub counts. The lead re-ran the scan and
both are right under different definitions — and the definition matters:

- **Deduplicated rows** (distinct out-records + distinct in-records, the number the
  cabinet displays): only **1 of 74** zettels exceeds 10 — `sase_is_a_meta_harness`
  (16 rows: 6 out + 10 in). `plan_mode_is_a_gate` has 8 rows.
- **Raw mention occurrences** (grk's count): `plan_mode_is_a_gate` and
  `agents_are_single_turn` have 15 inbound mentions each, because 45 of the 161 links
  are hidden `🤖 Rec:` duplicates of visible verdict links.

**Resolution:** the cabinet must deduplicate by record (one row per neighbour per
direction, with a quiet `×N` mention count), and the open/closed threshold counts
**displayed rows**. With `open_up_to: 10`, 71 of 74 zettels open, 2 show no cabinet
(no links), 1 hub starts closed. That matches Bryan's intent almost everywhere.

## Explicit requirement adjustments

Changes to the request as written, each unanimous or lead-resolved (resolution notes in
[the next section](#researcher-disagreements-and-lead-resolutions)):

1. **ADJ-1 — `#` is capture spelling; the vault stores `[[<album>/<stem>|<Title>]]`.**
   Unanimous. The alias text is sanitized like `[!records]` index rows. A later retitle
   does not rewrite old notes (dated notes are history); the cabinet always shows
   current titles. Renames are safe via `alwaysUpdateLinks`.
2. **ADJ-2 — exact-or-refuse, never a tag.** In record note text, any `#token` Obsidian
   would read as a tag must resolve (case-insensitively) to a sibling record stem or the
   capture refuses with `record_ref_unknown`, offering up to three "did you mean"
   rewrites plus a **Keep as text** rewrite to `\#word`. No closest-match guessing at
   commit; no auto-apply ever. This kills today's silent tag-minting. It is the `!`
   compatibility change.
3. **ADJ-3 — refs live only where note text is written.** Note bullets (first-level,
   nested, inside bold groups) and an update's parent-line text (which is its first
   note). A **create** title refuses (`record_ref_in_title`, "put the link on a
   bullet"); `key:: value` field values stay opaque; routes, clips, code spans, `\#`
   escapes, comments, wikilink interiors, and URLs are protected. Glued `#` (`C#`,
   `##`) stays prose.
4. **ADJ-4 — `#hide` stays reserved** and appears in the menu as a utility row while
   the query prefixes `hide`. A record stemmed `hide` is reachable only via `[[`.
   Parent-line `#hide` keeps today's refusal quirk.
5. **ADJ-5 — self-refs refuse** (`record_ref_self`) and the menu never offers the
   current record. The 13 legacy eat self-links prove they are noise; the cabinet also
   excludes them.
6. **ADJ-6 — the threshold is config, not a hard-coded 10.** Ship
   `cabinets.record.links: { open_up_to: 10 }` in Bryan's chezmoi-managed Bob config;
   the built-in default stays closed like every cabinet. Count = [displayed rows](#reconciled-numbers-for-the-threshold)
   (deduped, both lanes; a mutual pair is one row per lane). Session-latched; explicit
   toggles win; a live count change never folds an open cabinet.
7. **ADJ-7 — zero links ⇒ no cabinet** (existing "empty catalogs get none" rule). The
   `#` menu does the teaching.
8. **ADJ-8 — scope stays same-album.** Cross-album destinations remain ordinary `[[`
   links and never enter this cabinet or the `#` namespace. Matching is item-local: a
   bulk draft with two albums resolves each item against its own album; task items keep
   `#type` untouched.
9. **ADJ-9 — the record card's `n` footer renames `Links 3/104` → `Walk 3/104`** so
   the cabinet owns the word "Links". Keys and behavior unchanged. (The footer label is
   shared across note types; v1 scopes the copy change to record cards and files a
   follow-up on renaming it elsewhere.)
10. **ADJ-10 — added: inbound context snippets, mention jumps, broken-link surfacing,
    and a capture-preview Links row** (see [design](#recommended-design)). A bare list of titles would not
    answer "why is this linked?"

## Researcher disagreements and lead resolutions

| Question | Positions | Lead resolution |
| --- | --- | --- |
| What does accepting a completion row insert into the draft? | cdx/grk/mus: the full wikilink. cld: the compact `#stem`; commit expands | **Insert `#stem`; commit expands.** Commit-time resolution is needed regardless (paste, unaccepted tokens — cdx and mus both specify `#stem` submit grammar too, so the real disagreement is tiny). The compact token keeps a one-line capture draft readable and editable (no bracket-fighting on Backspace), matches capture's expand-at-commit idiom (`#fix`, `@eat/`, `%c`), stays correct under version skew (an older Mac inserting the raw replacement still commits correctly), and the live preview + preview Links row supply the WYSIWYG confirmation. Pure UX choice, reversible later; grammar identical either way. |
| Unknown `#word` at submit | cdx/cld/mus: refuse with rewrites. grk: leftover prose | **Refuse** (ADJ-2). grk's prose passthrough recreates the accidental-tag trap the vault already demonstrates. The one-keystroke "Keep as text" rewrite preserves the escape hatch. |
| Reserved clock-tag spellings (`#on`, `#off`, `#offclock`, `#off-clock`, `#untracked`) — today accepted as literals on record notes | cdx: preserve as literals. cld/grk/mus: silent | **Treat uniformly: exact-or-refuse like any other token; only `#hide` stays reserved.** One rule ("in a record note, `#` names a sibling; `#hide` hides") beats five invisible exceptions that would keep minting tags. This is an explicit compat change inside the same `!`; call it out in the changelog line. If Bryan objects, cdx's literal-preservation is the fallback. |
| Quoted titles `#"Pho House"` and `|alias` submit syntax | cdx/mus: support. cld/grk: stems only | **Stems only in v1.** All 311 live stems are bare-token spellable; completion matches on titles and aliases and inserts the stem; `[[` remains the universal escape. Quoted-title identity adds a second namespace with duplicate-title ambiguity (cdx itself documents the ambiguity cost) for no demonstrated need. |
| Cabinet lanes | grk: three groups (Both ways ⇄ / Out / In). cdx/cld/mus: two lanes, mutual marked | **Two lanes** — `LINKS TO` then `LINKED FROM` — with mutual pairs marked `⇄` in both. Simpler threshold math, no split identity for a mutual neighbour. |
| Row order within lanes | cdx: title order. cld/grk: album walk order | **Album walk order** (groups in outline pre-order). The cabinet then reads like the album the user already walks with `]n`; stable and meaningful. |
| Outbound snippets | cdx/grk/mus: excerpts both directions. cld: inbound only | **Inbound snippets only; outbound rows get a `↧` jump to their first mention in this note.** The outbound sentence is already on this card, right below; dropping it halves the height of a default-open cabinet. Revisit after real use — this is cheap to add later. |
| Hidden-note (`#hide`) link occurrences | cdx: exclude by default + count + session "Show hidden". cld: include muted, never show hidden text | **Exclude hidden occurrences by default, show a quiet hidden count, offer a session-only reveal** (revealed rows muted with an eye-slash, hidden text never used as a snippet). This follows the documented contract verbatim: hidden notes stay "out of every compiled projection… and \[the view] says how many it left out." Pairs that also have a visible mention keep their row via the visible occurrence. |
| Ship order | cld: cabinet first. grk/mus: capture grammar first | **[Cabinet first](#phase-1-links-cabinet-in-bob-plugins-only).** It needs zero bob-cli changes, lights up 161 existing links on day one, de-risks the visual design before the grammar lands, and the capture change independently rides the release train. |
| Completion context name | `record_ref` (cld) / `record_mention` (grk) / `record_link` (mus) | `record_ref` for the capture context and span kind; **Record Link** as the glossary/graph term for the derived edge. |

## Recommended design

### Phase 1 Links cabinet in bob-plugins only

A **derived** content cabinet on record cards, modeled on Prose: computed at render
time from Obsidian's metadata cache, no stored callout, no vault writes, no bob
subprocess, fail-open, warm snapshot during cache rebuilds
(`decisions:cabinets-absorb-catalogs-at-render-time` has nothing to hide).

**Membership — the Record Link rule** (document in `docs/records.md` and the plugin
reference; share fixtures with any later CLI implementation). A Record Link is a
resolved internal link from record A to record B where:

- A and B are distinct, canonical, immediate Markdown children of the same album folder
  (album note, `tracks/**`, nested files excluded — use the plugin's existing record
  identity model, not a directory-prefix check);
- the link is a wikilink, Markdown internal link, or embed in A's body (heading/block
  suffixes resolve to the record; an embed counts once, never recursively), or a
  link-valued frontmatter property of A — excluding identity/managed keys (`parent`,
  `type`) via ownership knowledge;
- it is **not** on A's recognized generated walk line (filter by occurrence provenance:
  an authored body link to a walk neighbour **does** count);
- it is not inside a hidden (`#hide`) note root (excluded by default per the hidden
  contract; counted and revealable per session).

A **broken** outbound link is an unresolved path under `<album>/` (not `tracks/`);
only explicit album-folder paths qualify — never guess that a bare unresolved name was
a sibling.

**Layout.** Position: directly above Properties; on a record card it numbers `-1`
(Properties `-0`), and `--` steps it — records with no links keep today's details-fold
rung. Standard cabinet chrome. Two lanes, walk-ordered, deduped per neighbour:

```text
▾ Links                  → 2 · ← 8                                   -1
  LINKS TO · 2
  → ⚓ Host-owned Completion    🧰 Agent Workbench   ⇄   ×2   Dec 8   ↧
  → ⚓ Agents Are Single-Turn   🔁 Turn, Session…         Dec 8      ↧
  LINKED FROM · 8
  ← 📎 A Gate Is an OR of ANDs                        ×2   Dec 8
       Fold → to do the gate's anatomy in one sentence: OR names …
  ← 📎 Bead Lifecycle           🔮 Future Work             Dec 8
       Alternative host: Plan Mode is a Gate, where the post …
▸ Properties · 11 keys                                               -0
⏮ 🧰 Agent Workbench        ▮■▮▮▮▮▮▮        🎨 Artifacts ⏭
```

Row anatomy: direction glyph (accent `→`, muted `←`, words in the lane header — never
color alone), status emoji + title (internal link, hover preview, Mod-click new tab),
group chip only when the neighbour's walk group differs from this record's, `×N` for
multiple mentions, newest-mention date in dated albums. Inbound snippet: one muted
line, newest visible mention, stamp removed, Markdown stripped, lazily read
(`vault.cachedRead`) only while the cabinet is open, reserved line height so filling
never shifts layout; clicking it jumps to the mention in the source record. Broken
outbound rows render dotted with `· not in <Album>` plus an amber `⚠ N broken` header
chip; problems never auto-open the cabinet, and broken rows never create notes on
click. Closed header still tells the truth: `→ 2 · ← 8`, hidden count when relevant.

Liveness: memoized one-pass album index keyed by membership fingerprint, invalidated on
`metadataCache` changed/resolved/deleted and vault rename events for the folder;
remove old edges before adding new; a capture commit on A repaints a mounted card for B
without reopening; never mislabel cache-unavailable as "no links". Accessibility and
responsive behavior follow existing cabinet rules (labelled lists, focusable rows,
narrow-mode clamping, reduced motion, forced colors). [The capture-to-inbound diagram](#figure-capture-to-inbound) traces the proposed handoff: bob-cli resolves the compact capture token and writes an ordinary titled wikilink, while the target card derives its inbound row from Obsidian metadata.

<div id="figure-capture-to-inbound">

```mermaid
---
title: "Proposed: from capture to an inbound row"
config:
  sequence:
    actorMargin: 20
    width: 130
    mirrorActors: false
    messageMargin: 24
---
sequenceDiagram
  autonumber
  participant UI as Capture panel
  participant CLI as bob-cli
  participant STORE as Vault + cache
  participant CARD as Target record card
  UI-->>CLI: Request record<br/>completion
  CLI-->>UI: Return compact<br/>hash + stem token
  Note over UI: User explicitly<br/>accepts a row
  UI-->>CLI: Submit draft with<br/>hash + stem token
  CLI-->>CLI: Resolve using one<br/>current album snapshot
  CLI-->>STORE: Write ordinary<br/>titled wikilink
  STORE-->>CARD: Metadata-cache<br/>change event
  CARD-->>CARD: Derive same-album links<br/>repaint inbound row
  Note over CARD: No vault writes<br/>No bob subprocess
```

_In the proposed successful path, bob-cli writes the wikilink; Obsidian metadata drives the target card’s inbound row without another vault writer._

</div>

Config (chezmoi): `cabinets: { record: { links: { open_up_to: 10 } } }` — the plugin's
config validator must accept the new key.

### Phase 2 record refs in bob-cli then Mac

**Grammar of `#stem` refs.** In note text of a claimed record item only (ADJ-3). Token: `#` at a
Tasks-style left boundary (line-text start, whitespace, `(`, `[`, `{`) followed by a
maximal Obsidian-tag run `[\p{L}\p{N}_/-]+`; right boundary at whitespace or token
punctuation so `(see #first_watch).` and `#first_watch's eggs` keep their punctuation
and apostrophes as prose. A run containing `/` refuses (would be a nested tag; existing
`#health/x` style text gets the Keep-as-text rewrite). All-digit `#123` is not an
Obsidian tag: it resolves if a stem matches, otherwise stays literal. Protected regions
are exactly the `is_exact_hide_tag` set: code spans, `\#` escapes, `%%…%%` and HTML
comments, wikilink interiors, Markdown link destinations, autolinks, URLs. Resolution
matches case-insensitively against the album's addressable sibling stems
(`is_addressable_update_stem`, already loaded by `with_existing`); unknown/self/title
placements refuse per [ADJ-2/3/5](#explicit-requirement-adjustments) with rewrites, failing the batch with no partial
writes; resolution happens against one current album snapshot at the transaction
boundary, and dry-run and commit share identical resolved bytes. [The record-hash resolution diagram](#figure-record-hash-resolution) maps outcomes for eligible, unprotected tokens other than `#hide`: a case-insensitive sibling-stem match resolves, self and unknown refs refuse, and unmatched all-digit tokens stay literal.

<div id="figure-record-hash-resolution">

```mermaid
---
title: "Proposed: resolve, refuse, or keep literal?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 140
---
flowchart TD
  MATCH{{"`**Exact stem match?**<br/>Case-insensitive`"}}
  SELF{{"`**Current record?**`"}}
  DIGITS{{"`**All digits?**`"}}
  LINK["`**Resolve link**<br/>Write titled wikilink`"]
  SELFERR["`**Refuse self**<br/>No partial writes`"]
  LITERAL["`**Keep literal**<br/>Unmatched digits`"]
  UNKNOWN["`**Refuse unknown**<br/>No partial writes`"]
  REWRITE["`**Offer rewrites**<br/>Suggest or escape text`"]
  MATCH -.->|Yes| SELF
  MATCH -.->|No| DIGITS
  SELF -.->|No| LINK
  SELF -.->|Yes| SELFERR
  DIGITS -.->|Yes| LITERAL
  DIGITS -.->|No| UNKNOWN
  UNKNOWN -.->|Offer| REWRITE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class MATCH,SELF,DIGITS decision
  class LINK,LITERAL,REWRITE outcome
  class SELFERR,UNKNOWN risk
  class MATCH,SELF,DIGITS,LINK,LITERAL,REWRITE,SELFERR,UNKNOWN proposed
```

_For eligible, unprotected, slash-free tokens other than #hide, exact stems link; self/unknown refs refuse; unmatched all-digit hashes remain literal._

</div>

**Completion (`record_ref` context).** Replaces the wrong task-type menu on record
items everywhere it opens today; **no auto_apply**
(`decisions:capture-type-expansion-types-the-lead`; wrong-link cost exceeds wrong-type
cost, and record titles collide — cdx, grk, mus all concur). `/` alias needs nothing
new. Rows reuse the `record_target` shape plus: `replacement` = `#stem`,
`cursor_after` after the stem (no trailing space — the next key is often punctuation),
group `{key,label}` from `walk_by`, `detail` = first suggested text field (the zettel's
claim, the restaurant's category), `already_linked` badge (still selectable), `#hide`
utility row while the query prefixes `hide`, album header (`Link a zettel · 📇 SASE
Blog Zettel`), `initial_selection: "none"` on bare `#` so Space restores the alias.
Ranking: empty query = current record's group first, then walk order (the list reads
like the album outline); typed query tiers = exact stem/title-slug → stem/title-word
prefix → alias prefix → subsequence/substring, ties same-group-first then walk order;
no popularity boost (it would bury the obscure records this feature helps recover —
cdx). Stale-response discipline: responses match the exact draft revision, caret, and
album snapshot; latest wins; a held Enter can never accept-and-submit.

**Preview and output.** `capture-parse` gains `record_ref` spans
(resolved/unknown/self states for editor highlighting); parse/dry-run/commit gain
`record.links` / `note_files[].links` arrays; human success copy appends
`· +N links → <Title>`. The Mac Record Card preview gains one display-only row
(`🔗 Links → ⚓ Plan Mode is a Gate`), amber with refusal chips when a ref is unknown.
All JSON additive; the refusal change and grammar bump ride one `!` commit
(`decisions:bob-cli-releases-ride-a-daily-train` — no version/changelog edits).

**Mac (after bob-cli lands).** New `recordRef` context case reusing the
`recordTarget` row surface, plus the group label, `linked` badge, dim `#stem` badge,
`#hide` row, span category, and the preview Links row. Version skew is acceptable both
ways: older Mac renders neutral fallback rows and commit still expands (confirm the
`case nil` fallback in `CompletionRowContent.swift` renders usably — cld believes so,
cdx is more cautious; verify on hardware); older bob simply never offers the context.
Watch the exact-SHA macOS CI run to green.

**Performance** (`decisions:capture-keystrokes-have-latency-budgets`). State each
lane's cost and bench before/after: `#` menu on record items ≤50 ms (type-menu
budget), picker first open ≤100 ms, local filtering ≤16 ms. Candidates come from the
same lazy album index `record_target` already reads — but note cdx's caveat: the
catalog is lazy *per invocation*; the implementation must not re-walk the album folder
per keystroke on cold caches. No vault-wide scans; a plain task draft pays zero
record-index cost; bounded payloads (the 107-row eat menu is 32 KB today — fine).

**Out of v1 capture scope:** `bob records new|update` envelopes unchanged (agents keep
writing full wikilinks); no quoted titles, no `|alias`, no cross-album `#`, no
forward refs to records created in the same draft, no record creation from unmatched
queries.

### Phase 3 ranked and deferred follow-ups

1. **Obsidian-side `#` suggester in record bodies** (Live Preview parity) via
   `capture-complete --links-only --record-refs -S <record>` so ranking has one owner;
   inserts the final wikilink directly (no commit step).
2. **Same-album boost for native `[[` completion** inside record notes (cheap,
   benefits Source-mode editing).
3. **Draft-local targets**: a "In this draft" completion group resolved against the
   bulk-capture overlay, making "create two zettels and link them" one capture.
4. **Link fields as typed relations** — ask Bryan whether the zettel album should gain
   a validated `host` link field (turning 51 "📎 Fold → …" sentences into a queryable
   value; `decisions:card-editors-cover-authored-type-fields` then requires its editor
   coverage). Field-backed cabinet rows would wear the field label (`← Host of 8`).
5. **Agent surface**: `bob records links <album/stem> -f json` + a
   `record_link_broken` finding in `bob albums check`, implementing the same documented
   Record Link rule via shared fixtures (agents wrote most zettel links; they need the
   inbound view too).
6. **Album-level triage**: in-degree badges / orphan counts on the album Records
   cabinet; "also linked from N notes outside this album" line.
7. **Unlinked-mention suggestions** (explicit acceptance only, never mixed with real
   links).

### Rejected approaches

Rejected by consensus: improving `[[` alone (vault-wide, three
keystrokes, leaves the tag trap); `~` relation syntax (means labelled task relations;
records need no labels/effects); writing `LINKS`/`LINKED FROM` lines or `backlinks:`
metadata into records (a second writer that churns authored dated notes — derive
inbound instead); Dataview/Bases blocks or the native backlinks pane (noise, outside
the card contract); stored `#name` (the tag fork); cross-album `#`; auto-creating
records from unmatched refs; relationship types/graph canvas now.

## Acceptance sketch

- `plan_mode_is_a_gate`: Links opens by default, `← 8` in walk order with snippets;
  hidden Rec duplicates collapse into `×2` only after reveal (default view counts
  visible mentions).
- `sase_is_a_meta_harness` (16 rows): starts closed, header `→ 6 · ← 10`.
- No record shows walk neighbours, track pages, the album index, itself, or the 13
  legacy eat self-links.
- Committing `- complements #plan_mode_is_a_gate` writes the aliased wikilink; an
  already-open target card gains the inbound row live; success copy names the link.
- `/` after a space on a record bullet opens the record menu; `#fi` no longer proposes
  `#fix`; `#h` offers `#hide`; `#plan_mode_gate` refuses with rewrites and writes
  nothing; create-title and self refs refuse; field values and code spans stay inert.
- `--` steps Links on linked records and still folds details on unlinked ones.
- Bench numbers stay inside the frozen Mac p95 table; no album-body reads on ordinary
  task keystrokes; cold-open and 4N-record scaling tested with file-open counters.
- Mac-only changes gated on the exact-SHA macOS CI run; a realistic end-to-end pass
  (create a record with two refs, find it from an inbound row, jump to the sentence,
  rename a target, delete a source) stays understandable throughout.

## Open questions with recommended defaults

1. **Accept-insert form** — default: `#stem` compact token, commit expands. (Alt: full
   wikilink; one-line change of `replacement`, decide at implementation review.)
2. **Unknown `#word`** — default: refuse with ≤3 did-you-mean rewrites + Keep-as-text.
3. **Clock-tag spellings on record notes** — default: uniform exact-or-refuse (only
   `#hide` reserved); explicitly flagged compat change inside the `!`.
4. **Hidden-note links in the cabinet** — default: excluded, counted, session reveal.
5. **Outbound snippets** — default: none (jump affordance only); add after use if
   missed.
6. **Threshold** — default: `open_up_to: 10` on displayed deduped rows, shipped as
   chezmoi config; built-in stays closed. [Only one zettel hub starts closed today](#reconciled-numbers-for-the-threshold); if
   Bryan wants hubs open, raise his config to 20 — no code change.
7. **Footer rename scope** — default: record cards only in v1 (`Walk 3/104`);
   file a follow-up for other note types' footer copy and the "links footer" glossary
   alias.
8. **Cabinet name** — default: **Links** (Bryan's word, Task Card precedent), with a
   new glossary term **Record Link** distinguishing it from Link Walk and Task Link.
9. **Zettel `host` link field** — default: stays prose in v1; put the question to
   Bryan alongside [phase 3](#phase-3-ranked-and-deferred-follow-ups).
10. **Mac rollout gating** — default: additive JSON + neutral-fallback rendering,
    verified on hardware/CI; add a negotiated capability flag only if the fallback
    proves unusable (cdx's stricter option).

## Governing decisions and memory follow-ups

Governing: `decisions:mac-capture-is-a-thin-client` (bob owns resolution, rows, copy —
no Swift/JS grammar), `decisions:capture-keystrokes-have-latency-budgets`,
`decisions:capture-sigils-say-where-what-how` (**partly superseded by this feature** —
a free `#` in record note text gains a meaning; needs a new decision record),
`decisions:capture-type-expansion-types-the-lead` (no auto-apply),
`decisions:cabinets-absorb-catalogs-at-render-time` (derived cabinet, nothing hidden),
`decisions:album-tracks-are-stored-projections` (tracks excluded),
`decisions:capture-reserves-clock-tags` (touched by [open question 3](#open-questions-with-recommended-defaults)),
`decisions:card-editors-cover-authored-type-fields` (phase-3 link field),
`decisions:bob-cli-releases-ride-a-daily-train` (`!`, no version edits).

Memory changes to propose at implementation time (via `/sase_memory_write`): a new
decision *In a record note, `#` names a sibling record*; glossary term **Record Link**;
updates to Record Card, Cabinet, and Capture Alias strands — and fix the stale Record
Card strand line "`-1` toggles Records" (the plugin reference says record cards have no
numbered cabinet today; lead confirmed the strand text).

## Question and provenance

**Lead researcher consolidation**, 2026-12-09. Merges four independent reports —
[`record_links__cdx.md`](record_links__cdx.md), [`record_links__cld.md`](record_links__cld.md),
[`record_links__grk.md`](record_links__grk.md), [`record_links__mus.md`](record_links__mus.md) —
plus the lead's own verification probes (bob-cli `a5ce8a61` workspace, bob-plugins
`master`, live vault scan, decisions roster, and glossary reads).

**Question.** Bryan wants effortless references between record notes in the same album
when leaving a note on a record from the capture panel: `#<record_note_name>` syntax
(since `#<type>` is invalid there), excellent completion on `#`/`/` after a space, and a
"Links" cabinet on the record card showing inbound/outbound same-album links, default
open unless >10. Critique the plan, adjust requirements, recommend a solution.

Four independent researcher reports (this directory), each with its own live-vault
and code probes; lead verification on 2026-12-09: bob-cli workspace greps
(`completion.rs:2445` TaskType branch, `record.rs` refusal/hide/addressable functions),
bob-plugins greps (`240wa` cabinet kinds — no `links` key; `124-links-walker-footer.js`
"Links" label; `docs/record-card.md:53`), `docs/records.md:1188` hidden-notes contract,
an independent Python scan of `~/bob/sase_blog_zettel` (161 occurrences, 112 directed
pairs, rows-vs-occurrences reconciliation), the decisions roster, and glossary strands
(Record Note, Record Card, Album Note, Cabinet, Capture Alias, Link Walk, Walker
Footer). Figures: cdx's concept SVG and grk's three rendered Mermaid figures live
beside the researcher reports in this directory. No implementation, Mac latency
measurement, or usability test was performed; the ten-row threshold, ranking weights,
and snippet density remain post-ship tuning values.
