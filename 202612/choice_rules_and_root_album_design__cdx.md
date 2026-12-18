# Pick the topic once. Find the question from Dev.

**Design research · cdx · 18 December 2026**

For `bob.md#^choice-field-rules` and `bob.md#^root-albums`, in that dependency order. This is a design recommendation. No live album, record, task or glossary was edited.

**Build both features.** The best first improvement is to stop asking for a fact the user just supplied indirectly. Pick **Paperclip** and see **Area → Dev** before saving. Open Dev later and see exactly how many questions belong there. Keep a podcast's area independently editable. An album can span areas even if no choice determines its area.

The other payoff is earlier guidance. Bob already knows that a beat in the current draft needs a role. Today it can tell you that *after* its picker says you're done.

## What I verified

I read the two task blocks with `bob query`, inspected `bob albums list -f json`, `bob records show`, `bob records check -f json` and `bob areas list`, and cross-checked the relevant field distributions with read-only queries. This snapshot has 9 albums, 316 records, 18 areas and no album or record errors or warnings. Informational findings still matter.

| Collection | Current evidence | Consequence |
| --- | --- | --- |
| Questions | **`question.md`**, `question/`, `@question/`, noun `question`, parent Dev. Zero records. Required Topic and Ask, optional Answer. Seven current topic tracks. Explicit `walk_by: topic`, facets Ask and Answer. | Replace the unused area categories with **Paperclip**. Keep the singular route and the intentional topic walk. Check links to the seven pages before retiring them. |
| Podcasts | `podcasts.md`, `@podcasts/`, noun `podcast`, parent Dev. 15 records, 9 subscribed and 6 unsubscribed. Required Status and free-text Category, optional URL. Three status tracks. No explicit walk. | The automatic area walk belongs here. Category remains a topic. Do not turn free text into an assignment rule. |
| SASE Blog Zettel | Project-owned, 76 records. 68 To write, 5 Placed, 3 Cut. All 73 active records have a role and order. 20 anchors, 53 folds, only 50 hosts. All three hostless folds are in Intro. 14 active beats lack cues, all To write. | Surface the existing active-status requirement. A universal Fold → Host rule breaks three valid beats. Requiring cues for all active beats creates 14 new problems. |

The current Questions choices are `dev`, `job`, `gtd`, `cash`, `body`, `love` and `ideas`. There is no Ideas area. The old Job description even directs interview questions there. The task specifically assigns **Paperclip → `[[dev]]`**. Follow that instruction and retire the misleading guidance. Do not invent a mapping for Ideas or infer assignments from descriptions.

### Three probes that changed the design

1. **The picker has a real blind spot.** On the installed Bob (`0.10.0+55.ge4fcad5`), the draft below returned `ok: true`, empty `missing` in `capture-parse`, and no candidates from `capture-complete -n`. Yet `capture -d` refused with `prose_role_required`. Adding `- role:: fold` succeeded in Intro. Changing only the section to `what` then failed with `prose_host_required` and two eligible anchors. This is a useful before/after test.

   ```text
   An original test @sase_blog_zettel/
   - status:: to_write
   - claim:: A test claim.
   - section:: intro
   ```

2. **A generic Link leaks wrong options.** In a disposable vault containing `root.md`, an area `dev.md` and an album `question.md`, I used a required `area` field with `values: link`. After Topic, completion offered Dev, the album itself and the root. Dry-run accepted `area:: bogus` with no such note. Restrict both the candidate source and the committed value.
3. **Discovery has two paths.** Changing that fixture's parent to `"[[root]]"` produced `album_parent_kind` in the album report, but the same capture dry-run still succeeded. The hot path checks the claim from the album header and the full registry resolves parent kind. Both must recognize and enforce the same new contract. The installed parser also rejected `values: area` and a trial `set` choice attribute with `album_schema_invalid`. Deploy readers everywhere first.

I tested existing behavior only. The new interactions, YAML keys and JSON extensions below are proposals. Source references below use bob-cli `1766b7f7`, bob-plugins `7ec3d311` and bob-mac-capture `bc5845a8`. The installed CLI and inspected source have different revisions.

## The experience to design first

### Filing a question

Type a short title and `@question/`. The next missing field opens the existing Topic picker. For a single option, a deliberate Return selects the highlighted row. Leave future questions unassigned until then.

```text
❓  QUESTION                                    Questions
    First month

    Topic         Paperclip                     → Dev
                  Questions for the Paperclip interview.
    Area          ● Dev                         from Topic
    Ask     *     What would a good first month look like? │
    Answer        Add later
```

The accepted draft stays short. The area appears in the preview and is written to the record, with no synthetic bullet competing with a later change of mind.

```text
First month @question/
- topic:: paperclip
- ask:: What would a good first month look like?
```

The picker goes directly to Ask. No area keystroke, duplicate link, second confirmation, new sigil or prompt for Answer. If the title already contains the full question, offer **Use title** as a Bob-authored Ask candidate that inserts the literal text. Keep that shortcut optional and preserve independent short titles. Never silently treat a headline as the question.

If a pasted draft includes `area:: job`, keep that text and show **Paperclip sets Area to Dev. Use Dev · Change topic** next to Area. **Use Dev** removes the conflicting override with a server-provided edit and refreshes the preview. An explicit empty value also gets a visible repair action. Clicking a derived value in the editor focuses its determining choice. The ordinary note link still navigates.

### Filing a podcast and editing a beat

For Podcasts the Area row is a normal required picker. Show the existing area hue dot, title, disambiguating path or ancestor, and one quiet summary line. Search stems, titles, aliases and breadcrumb words, rank exact then prefix then substring, use prior album frequency only to break ties and stable path last. With an empty query show frequently used areas once at the top, then the remaining area tree. **Fun** shows **Love › Fun**. Include child areas. No create row, headings, blocks, task links, stale history or free-form save. A typed exact unique name can save. An ambiguous one offers path-qualified alternatives. Never preselect based on the show's category.

In the Record Card, keep digits for choices and preserve the existing fast save when all consequences are satisfied. Picking **To write** on a seed with no role instead opens **Role · needed for To write** in the same sheet. Carry the unsaved status in a visible header. Picking Fold invokes the existing eligible-host stage when needed. Save the whole change once. Esc backs out of the picker, then discards the staged change. A single Undo restores every affected value. An already filled role costs no extra gesture.

### Authoring the rule

Use the Album Schema Card's existing `=` → choice edit or `c` add flow. Beneath Description put a compact **When selected** row. Choose **Set value** or **Require field**, then an eligible field, then its normal typed control only for Set. Hide the source, reserved keys and invalid destinations. A field-level **Every choice sets → Area** switch makes the Area picker appear automatically during Add Topic. The author types the topic and its one-sentence description, then picks an area. No YAML, field-key typing or separate Rules screen.

```text
Topic                                      Every choice sets  Area
  📎 Paperclip                                      → ● Dev
     Questions for the Paperclip interview.

When selected      Set value     Area       ● Dev    Change…
                   + Add rule

0 existing questions affected                 Esc back    Save ↵
```

For a populated choice show **7 questions would disagree · Review 7** before save. Preview named rows, old/new values, affected cabinets and walk effects. Changing a rule never bulk-edits records behind Save. Include rule removal, exact Undo and a jump from a finding to the choice. Use the existing Parent picker's arrow keys, Ctrl+N/P, Enter, Escape and focus behavior. Preserve IME and the caret. Do not claim a new global shortcut. Keep structure moves independent of rules.

## A small rule language with a precise write contract

Proposed excerpt from `question.md`. Preserve the rest of the current metadata. In Bob, `values` declares the field kind. The new area kind stores a normal quoted wikilink in the record.

```yaml
parent: "[[root]]"
type: "[[album]]"
walk_by: topic
index_facets: [ask, answer]
record:
  noun: question
  dated_notes: true
  fields:
    topic:
      required: true
      description: Choose the subject or conversation this question belongs to.
      always_sets: [area]
      values:
        paperclip:
          label: 📎 Paperclip
          description: Questions to ask in the Paperclip interview.
          sets: {area: "[[dev]]"}
    area:
      values: area
      required: true
      description: The area served by the topic, set when you choose it.
    ask:
      required: true
      description: The exact question to ask, phrased so it stands alone.
    answer:
      description: The best answer so far, left blank until known.
```

**Three pieces, two effects.** A single-value Choices field triggers on the exact stored key. A choice's `sets` maps target keys to fixed typed values. `requires: [role]` on a choice makes Role mandatory while that choice is active. The optional field declaration `always_sets: [area]` checks completeness at schema time. It adds no third effect. Without this check, the next added topic could silently reintroduce manual area entry. Scope it to fields that need full coverage, independent of album name.

For example, in an ordinary album with a Status choice and optional text field `reason`, use the following choice under `status.values`. Choosing it with no Reason opens that field. Supplying Reason first is also legal.

```yaml
declined:
  label: Declined
  description: We considered the invitation and decided against it.
  requires: [reason]
```

Store effects beside label, description and parent. A subchoice gets only its own effects. Moving or reordering it cannot redirect records. Reuse the normal scalar/list validators, exact choice keys, bounds, ordered literal arrays and canonical link identity for Area. Require a nonempty value after normalization. Numeric zero counts. Reject relative dates in fixed literals, since "today" would change meaning tomorrow. A list assignment replaces the whole list. A conditional requirement on a list needs at least one valid member. Keep list-valued triggers, parent inheritance, cross-record lookups and user-authored expressions out of the first version.

**Keep evaluation one pass.** Validate the complete proposed schema after parsing all fields. Refuse unknown keys, self-targets, duplicate or contradictory instructions, cycles and any Set into another rule source. Allow several requirements to converge. Allow only one source field to assign a given target, though many of its choices may do so. Setting entails presence. Reject deletion of a referenced field or target choice unless the same envelope repairs every reference. Preserve existing bound-prose locks and Bob-managed Order. A schema error identifies the source choice, target and repair, holds unsafe operations for that album and leaves unrelated albums usable.

### What gets written

Use one Rust evaluator with a typed before image, explicit edits (including explicit empties), the effective source choices and a resolution snapshot. Return planned edits, reasons, ordered missing fields, conflicts and the after image. The resulting data drives completion and preview as well as writing. Keep the derived reason out of YAML. Prioritize a missing controlling choice over its still-unresolved target, even when the target is declared first. Then use declared order among actionable required fields. Filter `-F area` to the single forced value plus the route back to the controller while a mapping is active.

| Situation | Result |
| --- | --- |
| Create | Apply ordinary defaults only to omitted inputs. A chosen or defaulted source activates its rule. A fixed value beats a target default. Fill the omitted target before testing required fields. |
| Equal explicit value | Accept once. Resolve area aliases to the same path and emit canonical spelling on write. |
| Explicit conflict, invalid input or explicit clear while forced | Refuse the whole operation with source, expected value, actual value and repair. Never discard typed text. |
| Controller changes, target omitted | Fill an empty target. Replace the prior value automatically only when it matches the **previous** rule's fixed value. Preview the change. If an independent stored value would be lost, offer a single explicit replacement action that includes both edits. |
| Controller stops applying | Drop the constraint. Keep persisted data. Discard only unsaved values supplied solely by the old rule, restoring the prior draft. Ordinary required fields still apply. |
| Existing inconsistent data | Check the actual stored values without simulating a fill. Flag missing or wrong values. Require a fix on creation, activation, or edits to the implicated fields. Let an unrelated note or correction through without laundering or rewriting the defect. |
| Schema remap | Report the resulting discrepancies and affected records. Repair explicitly with a reviewed batch. Do not claim the old target was automatically supplied when the old mapping is no longer known. |

Evaluate the final typed edit set independent of bullet order. Run local checks first, then the existing cross-record prose checks on the final overlay. Render projections only after both succeed. On failure write nothing. Include generated edits in `changes`, consequences, fingerprints and inverse operations. For example, switching topics from a Dev mapping to a Cash mapping undoes **both** Topic and Area together. A stale schema or changed area target invalidates the commit even if the record has not moved. For a separately submitted capture, bind reviewed effects to a server-issued digest of the draft, schema and relevant area identities. A changed digest returns a fresh preview for review. Plain CLI capture without a saved preview plans and guards the current state. A note-only edit never backfills other fields.

This borrows the distinction between presence and value conditions from [JSON Schema's conditionals](https://json-schema.org/understanding-json-schema/reference/conditionals). Presence alone cannot distinguish Paperclip from another topic. Validation alone also cannot supply the value. A small typed planner is sufficient. A generic expression interpreter would make ordering, reversibility and explanation much harder.

### Use the blog as the first consumer

Compile **To write → require Role** and **Placed → require Role** from the existing valid prose binding into the same effective rules, with origin `prose`. Show them as locked rows with **From prose binding** and a route to that setting. Keep the current `prose_role_required` error, the binding readiness test and the existing protections for parked records and unrelated edits. Share the predicate with the existing gate. Do not require a second authored copy in `sase_blog_zettel.md`. This is an intentional adjustment to the suggested pilot. It solves an observed problem with zero record rewrites. Use an explicit `requires` example in a non-prose test album too, so the authoring path is exercised.

Host eligibility depends on the other beats in the final section, including changes in the same batch. Keep it in `prose_rules.rs`. Feed its decision and eligible anchors into the same presentation when available. Never infer Anchor, auto-select the only host, clear a cue on parking or require placement merely because all five placed beats happen to have one. The current behavior follows `decisions:placement-facts-live-on-the-record` and `decisions:prose-albums-bind-one-authored-note`.

## Root albums have one owner and several entry points

**Identity.** A root album is an ordinary album whose parent is exactly the vault's `root.md` and whose records have a scalar, required `area` field of kind Area. Enforce the equivalence in both directions. Reject list, optional, plain Link, missing field, special Area on a non-root album and a second special Area field. Disallow an area default in v1 so missing evidence cannot silently file everything under Dev. Keep unrelated legacy text or link keys called `area` ordinary. Records keep `parent: "[[question]]"` or `"[[podcasts]]"`. No second owner, new note type, change to task attribution, or new `@root` behavior.

**Resolution.** Check the literal canonical root target and the exact existing sentinel, bypassing basename fallback. A missing `root.md` must not resolve to `sub/root.md`. For record values use the same eligible note inventory as Areas, including nested areas, excluding the sentinel, type notes, special hubs, archived/generated/conflict files and every non-area. Use vault-relative paths as identity. An explicit path must actually exist there. Accept bare exact stems or complete note links, reject ambiguous results and subpaths such as headings or blocks. Alias text helps discovery and never decides identity. Write the shortest unambiguous canonical target, e.g. `area: "[[dev]]"`. An area can be real despite a broken ancestor. Report the hierarchy error separately. Recheck existence and classification at apply. On rename or retype, report dangling choices and records, never pick a near match.

[Obsidian's property model](https://obsidian.md/help/properties) assigns types by property name across the vault and supports quoted internal links in Text. Area should be a Bob semantic kind with string storage. Check property conflicts before migration. Avoid a custom YAML object per record.

**Reporting.** Introduce an explicit album parent kind such as `vault_root`, keep the structural parent/owner `root`, and leave the task-style root identity null. Give healthy root albums a separate **Root albums** human group before the invalid bucket. Retain `-r` as the existing computed-root filter. Area membership is a separate query within the unfiltered report and must not multiply global album/record totals. The existing Root Card's Branches already accepts non-area direct children. Use that path for global discovery, including empty albums. Avoid a second dashboard, root callout or root crumb. See `decisions:vault-root-is-path-canonical` and `decisions:areas-hang-from-the-vault-root`.

### Make the Albums cabinet trustworthy at a glance

Illustration using the **proposed** podcast assignments below, before the first question is saved.

```text
DEV
⌄  Albums                           2 albums · 2 shared     −2

   ❓  Questions       ◇ ROOT                         0 here
       Questions worth asking and the best answers so far.

   🎙  Podcasts        ◇ ROOT                11 here / 15 total
       Podcasts to try, subscriptions, and listening notes.
```

Keep the album's own icon and title on the left. A small outlined **ROOT** badge with the Root Card tree glyph identifies why it is here. Use the host hue for the local number, tabular digits, a quiet denominator, normal contrast for text. Put the count on its own line in narrow panes. Accessible name **Podcasts, root album, 11 records in Dev, 15 total**. Keep the visible count primary and never rely on color, hover or emoji alone. The illustrated keycap follows the cabinet’s assigned position. Preserve ordinary owned rows and their group chips. Suppress global status and age chips on shared rows unless explicitly scoped.

The title opens the whole album. Hover or focus the number to peek at up to three local records. Activate it to open the first matching record in effective walk order, with normal tab/split and back navigation. Label the action **Open first of 11 in Dev**. The ring is still album-wide. With an explicit topic walk, records for an area need not be contiguous. Never jump to a guessed index heading or imply a filtered walk. Zero has no fake jump. Show **Paperclip files here** on focus.

**Membership decision.** Count each actual, valid area assignment once at the exact area. No ancestor rollup and no descendant duplication. A record in Fun contributes to Fun, never to Love. Also show a row when a valid choice explicitly sets this area even if there are zero records. This is my proposed interpretation of “areas that they link to.” It keeps Questions discoverable before the interview. Several mapped topics in Dev produce one row. An unmapped area with no records gets no row. A dynamic picker option by itself does not link an album to all 18 areas.

A complete report should satisfy `sum(area counts) + needs_area == album.records`. A missing, malformed, unresolved or rule-conflicting area goes into **Needs area**, never into the inferred destination. Surface the reason and the record link. Distinguish that from an incomplete scan, which yields **unknown**, preserves existing catalog bytes and prevents destructive cleanup from missing evidence. On a cold report omit counts, on a stale report retain the prior numbers marked **Updating**, on failure offer **Retry**. Never display an invented zero.

**Keep the current source contract.** Have `bob albums sync` write one stable Markdown link and a short “Root album” marker per linked area in the existing `[!albums]` callout, after direct albums and before nested groups. Keep counts, peeks and age out of the file. Only the first or last link changes membership. A capture writes its record and existing projections, never a set of area notes. Use the existing debounced sync path and explicit Sync action for missing/stale membership. Until first sync the row may be pending. The cabinet must still render the stored body and reveal it on uncertainty. A JSON-only replacement would violate `decisions:cabinets-absorb-catalogs-at-render-time`. Preserve `decisions:album-tracks-are-stored-projections` too. Do not mint an area track per area.

Compute one per-album membership map from the same complete record snapshot as the walk. Expose compact rows such as `{path, count, mapped, head, peek}` plus health and `needs_area`. Join on **album path and host path**. Do not reuse the existing owner-only predicate or scan all records for every area in JavaScript. For first/last changes, guard old and new hosts, membership, relevant headers, and the resolver's namespace against concurrent changes. With incomplete input hold affected deletions, including the old host if it cannot safely be inferred. Keep independent healthy regions repairable.

### Walk behavior

- Keep the authored selector distinguishable from the effective one. Report the effective field and origin, e.g. `walk.effective_by = "area"`, `walk.origin = "root_default"`. A valid explicit selector wins, including `topic` on Questions. Removing it returns to **Area · automatic** on a root album, **Title** elsewhere. Retain today's warning and flat fallback for an explicitly invalid selector, and show the repair. Do not write an implicit `walk_by` into YAML. Keep index grouping, tally and tracks independent.
- For the automatic ring, bucket by canonical area path. Follow the Areas tree in its stable preorder, with disconnected valid areas by path after the tree. Omit empty buckets. Use the existing title/path tiebreak within each. Put Needs area last. Reuse existing wrap, single-group, empty and singleton semantics. The visible rail can read **Dev 3/11 · Walk 3/15**. Keep `[n` / `]n` and `[N` / `]N`, repeats, footer, link panel and `records show` in agreement.
- Reuse one ordered projection in Rust with ordered record stems and group counts/heads. The desktop plugin can partition the ordered list by those counts after verifying sums, heads and current membership. Suppress uncertain group jumps during refresh. Its current Choices-only reconstruction would silently lose this grouping. Retain existing record-create radius writes, update-time lazy repair and guarded full sync. Never rewrite navigation while painting. Detect a moved area even when the album schema itself is unchanged.

## Where to implement it

Paths in the first four rows are under `src/native/` in bob-cli.

| Boundary | Evidence and proposed change |
| --- | --- |
| Schema | `records/schema.rs` has closed field/choice key sets, kind/storage mappings and semantic JSON. Extend those plus `albums/mod.rs` selectors, `albums/update/{protocol,ops,spans,plan}.rs` and report fingerprints. Support `choice.add/set` with `sets` and `requires`, and field add/edit with `always_sets`. Distinguish omitted, clear and replace. Preserve mapping attributes, YAML spelling/comments and inverse spans through reorder, description edits and removal. Include editor coverage parity tests. |
| Root contract | `albums/registry.rs` (`analyze_direct_parent`, `resolve_route_head`), `records/context.rs`, `capture_record.rs`, `areas/graph.rs`, `vault_links.rs` and `albums/create.rs`. Use a shared validator. Special-case `bob albums create root …` to scaffold the described required field and Base together. The existing create path requires an owner chain **and catalog rows**. A new empty root album legitimately has no area host. Do not relax ordinary create guards. |
| Record planning | `records/plan.rs` currently checks requiredness per field in `build_property` and validates only supplied updates in `plan_update`. Normalize first, resolve effects, then check presence. Connect `records/{check,show,update_batch,prose_gate,fingerprint}.rs`, `albums/prose_rules.rs` and capture's overlay. Share read-only evaluation for checks and card display. Keep the original effective schema fingerprint for unaffected albums. |
| Completion and projections | `capture_complete/records.rs` currently computes `remaining_missing` by subtracting the chosen key. **Evaluate the hypothetical choice** before returning its continuation, including when the last open field creates another requirement. Route `-n`, `-F`, partial `[[`, field menus, draft edits, `capture-parse`, preview and `completion/providers.rs` through the same facts. Update `albums/{walk,write,report,output,catalog,sync}.rs` and the update walk-replan predicate. |
| Bob Ledger Tools | In `plugins/bob-ledger-tools/src/`, inspect `241l` report decoder/invalidation, `241o` row model and `241p` painter, `241al` cabinet counts, `241y*` schema stages, `242n` typed stages, `242m` update session and `242t` walk grouping. The row model currently receives the album and day, with no host. The walk model rejects non-Choices. Pass the host, consume the server's order and invalidate on area classification or membership changes. Preserve Branches (`241td`) and direct-child navigation. |
| Mac Capture | `Sources/CaptureCore/CaptureRecordPresentation.swift`, `BobProcessClient.swift` and the panel's Record Card. Decode optional reason, effective requiredness, field action and consequence metadata. Honor server replacements and UTF-8 cursor offsets. Never parse YAML or recompute rules in Swift. Ignore out-of-order replies. |

Propose capability flags for rules, root albums and grouped area walks. Gate the editors and renderers independently. Keep existing keys meaningful. Add optional effect metadata such as `{field:"area", source_field:"topic", choice:"paperclip", effect:"set", display:"Dev"}` without inventing a typed range for generated values. On older readers show an upgrade hint or native source instead of a permissive text editor. Check strict clients for new enum values and mark any breaking CLI/JSON change with `!`.

Reuse the project's combobox and live status patterns. Highlighting previews, Enter commits the pick and Escape leaves the old value. Announce **Area set to Dev. Ask is next.** once, without moving focus to a toast. Respect reduced motion, forced colors and keyboard focus. These choices follow the [WAI combobox pattern](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/), [status message guidance](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) and [redundant entry guidance](https://www.w3.org/WAI/WCAG22/Understanding/redundant-entry.html). They also preserve `decisions:card-editors-cover-authored-type-fields`, `decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`, `decisions:album-subtracks-nest-by-choice-parent`, `decisions:album-fields-carry-descriptions` and `decisions:album-choices-carry-descriptions`.

## Migration and acceptance

**Ship readers and safe writers before data.** Start with rule evaluation, the prose pilot and both editors. Then add Area resolution, root creation, the walk and the area cabinet projection. Test with a disposable vault containing both new albums. Extend the existing `scripts/dev/bob-host-currency` pattern with a behavioral fixture that proves Paperclip fills Dev, a non-area refuses, and both walks resolve. Check every vault writer and syncing host, the deployed plugin and Mac client before any real schema change. Follow `decisions:bob-cli-releases-ride-a-daily-train`. Older clients can hold a whole album on an unknown key. Do not use the live vault to find out which ones.

**Prepare assignments for review.** The following is a proposed seed for a single migration preview, grounded in today's `category` values. Keep every category, status, URL, timestamp, note and stem. These assignments are a one-time judgment. Future podcasts get the picker.

| Area | Records | Basis |
| --- | --- | --- |
| Dev · 11 | `ai_daily_brief`, `practical_ai`, `java_pub_house`, `programming_throwdown`, `the_changelog`, `the_stackoverflow_podcast`, `corepy`, `python_bytes`, `talk_python`, `techmeme`, `twit` | AI 2, programming 4, Python 3 and tech 2. Check whether general news is leisure. |
| GTD · 2 | `gtd_podcast`, `productivity_cast` | Productivity. Include unsubscribed shows. |
| Fun · 2 | `the_pete_and_sebastian_show`, `ted_radio_hour` | Comedy fits. TED is labeled Ideas and is the least certain. Confirm the listening purpose before applying. |

**Convert each album from a fresh snapshot.** Two independent guarded conversions make rollback easier than one vault-wide rewrite.

1. Recount and compare fingerprints. For Questions, check all seven old track paths for manual edits and inbound links, including links outside indexed views. A query for explicit topic-track paths returned no hits. Indexing exclusions and alternate link spellings make this weak evidence. Zero records does not prove there are no links. Stop for real references and give an explicit redirect or repair list. Check for any new questions, custom Base filters and new podcast records. Do not move `lit/podcasts.md` or `podcast_ref.md`, both reported as outside-folder children.
2. Use a narrow migration transaction or reviewed one-time helper with the existing guarded writer. Parent is identity and normal `field.add` starts optional. A sequence of live independent saves would violate the two-way root invariant. Stage the parent, Area schema, validated values for every existing member, and applicable topic rules in memory. Validate before/after reports, affected owner catalogs, record index and walk from that overlay. Present a dry-run diff and an explicit record-to-area manifest. Refuse an unmatched, changed or ambiguous row. Keep the old album and record preimages for rollback.
3. Convert **Questions first**. Replace the seven area topics with the described Paperclip mapping. Keep Topic required, Ask required, Answer optional, dated notes, facets and explicit walk. Convert **Podcasts** after reviewing the assignments. Keep `walk_by` absent. Both start under Dev. Its two formerly owned rows should become two marked shared rows with no duplicate. Under the candidate mapping GTD and Fun each gain one row.
4. Use the vault maintenance lock, pre-sync, preimage checks, scoped commit and post-sync discipline. Rehearse `bob albums sync -d` on the staged copy. Only `bob albums sync` may retire/create tracks. Review and run it after conversion, then require another dry-run to be clean for the touched data. Check both album and record reports, sample source-mode links and navigation on each host. A post-sync failure calls for sync recovery, never replay of the migration. For rollback restore the affected source preimages or revert the scoped changes after checking for new records, reconcile generated regions through sync, then roll back binaries if needed.

**Glossary deliverable for implementation.** Use a separate authorized memory decision for the requested `glossary:root-album` strand and review affected Album Note and Record Note definitions for corrections. Suggested definition follows.

> A **Root Album** is an Album Note parented to the vault's exact `root.md`. Each Record Note belongs to that one album and names one existing Area Note through its required Area field. The area’s Albums cabinet shows its local share. The record walk groups by area unless the album chooses a different field. The album is neither a task home nor a Root Parent.

This matters because *every* album file already lives at the vault root. Reserve “root album” for this relationship. Say “album at the vault root” in existing file-location diagnostics.

### What would convince me to ship

| Test | Pass condition |
| --- | --- |
| First capture | The Paperclip draft above changes Dev's Questions from 0 to 1 after refresh. No Area stop. Parse, `-n`, `-F`, dry-run, committed YAML, record show and card agree. A typed Job conflict fails without changing any file, including earlier items in a batch. |
| Conditional fields | In a small ordinary fixture a last-choice pick creates a required field and the next picker opens. In the blog fixture both active statuses request Role. Intro Fold passes, What Fold asks for a valid host. Existing 76 records need no edits. Parking preserves facts. |
| Reversibility | Test reversed bullet order, defaults, explicit empty, zero, typed lists, conflicting controllers, outline moves, remaps, stale record/schema, changed target and exact Undo. New unmapped Topics fail schema validation. Body-only edits preserve unrelated bytes. |
| Identity and isolation | Full report, fast claim and final writer agree on missing root, nested lookalike, stray root type, invalid Area kind, project, duplicate basename, path-qualified subarea, rename, retype, symlink escape, partial scan and a corrupt sibling album. No ordinary album changes behavior. |
| Navigation and presentation | Sum counts including Needs area. Test first/last move between areas, duplicate mappings, zero, unknown, single group, invalid explicit selector, wrap, and setting/clearing Topic. Verify desktop Reading and Live Preview, narrow panes, keyboard, screen reader, dark/light, stale cache, damaged regions and native fallback. A paint never writes. |
| Cost | Compare before/after `scripts/dev/bench_capture` and Mac `Scripts/capture-perf-report`. Budget p95 ≤100 ms picker open, ≤16 ms local filter, ≤150 ms settled preview and ≤25 ms first parse after commit. Use a validated cached area index, one shared lookup per request, incremental invalidation and latest-wins replies. No vault scan per key, process per choice or extra synchronous picker RPC. Check file opens at 1× and 4× vault size. A budget miss or >20% regression blocks landing under the current decision. |

Use `decisions:mac-capture-is-a-thin-client` and `decisions:capture-keystrokes-have-latency-budgets` for the capture gates. Compile changed Swift and verify exact-SHA macOS CI. Product references for these checks are bob-cli `docs/records.md` (owner catalogs, schema updates, beats, capture, walks and guarded updates), `docs/areas.md`, and bob-plugins `docs/albums.md`, `docs/record-card.md` and `docs/cabinets.md`.

## Is the complexity justified?

The strongest alternative is to leave both albums under Dev and add an optional area filter. It is cheaper, but still makes a comedy show look like a Dev possession, gives incomplete records no accountable home and does nothing for the missed Role prompt. Splitting albums by area solves ownership at the price of duplicate schemas, lost unified navigation and an extra routing decision on every capture. A fully computed, unstored area avoids remapping old files, but makes raw Markdown, native Properties and other readers depend on rule evaluation. The stored link is worth the explicit repair cost.

My **requirements adjustments** are to limit triggers to single choices and direct effects, require full mapping only where declared, expose the blog's existing active-role constraint once, allow explicitly linked empty albums to appear with a real zero, count exact areas only, and keep Questions' explicit Topic walk. The costs are a short delay before a new host row syncs and an explicit review when changing the meaning of a populated topic. Reconsider inheritance, area rollups or bulk remapping only after a real collection needs them.

### Recommended solution

Build a shared Rust planner for fixed values and conditional requirements. Prove it by making the blog ask for Role at the right time. Then ship the typed Area picker and root ownership together, with local counts and an automatic area walk. Migrate the empty Questions album first, verify **Paperclip → Dev** end to end, and convert Podcasts from a reviewed 15-row assignment list. The everyday success criterion is simple. Pick Paperclip once, type the question, and find it from Dev.
