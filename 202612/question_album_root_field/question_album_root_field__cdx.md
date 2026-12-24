# File question answers under the task’s root

Independent research for `bob-cli-15o` · cdx · 24 December 2026

**Build the automatic filing classification.** When Bryan reviews an agent’s answer, the card should already say where the record will go. One Enter should confirm a complete answer, with no topic lookup, topic creation or second classification prompt. Keep the human decision to accept the answer.

**I would change the storage name.** Show **Root** and return `form.root`, but store `root_parent: "[[bob]]"`. Obsidian applies a property type to the same name across the vault. A project already has Boolean `root: true`. A linked text property named `root` would ask the native Properties UI to treat that name as both a checkbox and text. [Obsidian’s property types and link format](https://obsidian.md/help/properties#Property%20types) document the constraint. Bob’s own project editor registers `root` as a checkbox in `bob-plugins/plugins/bob-ledger-tools/src/298x-plugin-property-editor-setting-ops.js:274`. The risk concerns native editing and display. YAML can represent both values and the Rust project reader ignores the flag on a record.

## What the vault actually contains

I used read-only `bob query` against the default vault. The exact `question.md` path matters because a generated tag page shares its stem. I checked `record.fields`, `walk_by`, `index_group_by`, `index_facets` and `tracks` on the album, grouped the direct question records by topic, inspected outgoing block links, and matched the three block IDs against `file.tasks` in their source notes. I checked note type, parent, task override and project flag. I did not read answer text for this comparison. These are observations from one snapshot. The roots below are deductions from the documented resolver, subject to revalidation when migrating.

| Existing subject | Current source of the task | Expected record link | Migration consequence |
| --- | --- | --- | --- |
| `bob` | `bob.md`, project under `dev` | `[[bob]]` | Same name |
| `bob` | `sase_bob.md`, project directly under `dev` | `[[sase_bob]]` | Bob as a subject is broader than this project |
| `fleet` | `dev.md`, area | `[[dev]]` | A machine-specific subject becomes a broad area |
| `paperclip` | `question/legends.md` has zero outgoing block links and no answer | `[[dev]]` if the existing area is approved as the fallback | No task root to recover. Preserve the open record |

All four carry `area: "[[dev]]"`. None of the three linked tasks showed a root override. The declared choices are `bob`, `fleet`, `paperclip` and `sase`, all setting `dev` through choice rules. The album has `walk_by: topic`, facets `ask, answer`, dated notes, and no reported track or explicit index grouping. The other two observed vault-root albums, `podcasts` and `quotes`, both require `values: area`. A separate scan found `sase_blog.md` using a Boolean frontmatter `root` and no populated `root_parent` property or matching album field.

Only **one of the three** linked records has a topic key identical to its current root stem. Three examples cannot predict future usage. They do demonstrate why copying `area`, looking up topics as filenames or deleting all the old labels loses information. The change is worthwhile if the main retrieval question is “Which work did this come from?” Keep searchable subject context for the exceptions. The current card already suggests a topic when there is a match in the task’s area and can take a single Enter. The real gain is eliminating a wrong guess or an extra trip through “Create topic” when a new project appears.

## Requirements I would change or clarify

1. **Use `root_parent` for storage.** This is a deliberate deviation from the literal `root` requirement. The label and filing response can still say Root. Reusing `root` literally would require accepting the native property conflict or separately renaming the project switch and its consumers. I would avoid that wider migration. The current record schema allows underscores and reserves only `parent`, `type`, `title` and `created` (`src/native/records/schema.rs:22–28,3153–3162`).
2. **Derive once, on first successful filing.** Filing can precede Done, including an explicit filing while open or a later repair. Changing the task’s location before filing should change the proposed root. Reopening, moving, reparenting or archiving after filing must preserve the record’s saved link. Keep an explicit correction possible through the record editor. Don’t add a second task field or background synchronizer.
3. **Keep taskless records valid.** A directly captured or manually maintained question record needs a selected, validated root and an ask. Allow an absent answer on those records. An actual task still needs its answer filed before Done. The unanswered fourth record makes this distinction material.
4. **Treat automatic classification and acceptance as separate operations.** Only Bryan files. Agent-authored answers keep the agent name, original minute, details and digest. No new “skip filing” route. Keep cancellation, duplicate and merge behavior, exclusions and the off-by-default switch. The narrow policy changes concern topic selection and root-album identity in `decisions:questions-file-before-done` and `decisions:root-albums-hang-from-vault-root`.
5. **Protect other albums.** Add a second supported identity for a vault-root album. Keep `values: area` strict, the existing create scaffold, unrelated choices and old albums’ bytes and semantics. This work gives no reason to migrate podcasts, quotes, or the project tree.

## Deriving and keeping the correct link

In `src/native/questions/file.rs::plan_filing` keep lookup, queued-ID checks, block-ID minting, record matching and answer reconciliation. Replace the selection starting at `questions.nearest_area(&found.relative)`. That helper only looks at the residence and collapses a project to its area (`questions/lookup.rs`). Instead expose a small method on `QuestionLookup` around the existing resolver. Conceptually, with the physical line from `found.contents`,

```rust
let home = homes.home_for_task(&found.relative, found.task.line_index + 1, line);
let target = home.root_parent;
```

Use `src/native/pomodoro_homes/resolve.rs::home_for_task`, `apply_root_state` and `resolve_note`, with the examples in `docs/pomodoro-homes.md` R2 and R11. This deliberately extends the reporting use of `[root::]` to the origin fact recorded at filing. Residence, routing and all task policies stay unchanged.

| Input | Result when filing a new record |
| --- | --- |
| Any non-inbox area, even a subarea | That exact area |
| Project under an area, or ordinary descendants | Outermost project before the first area |
| Nested `root: true` project | Closest marked project on that walk |
| Valid override to a leaf or wrapper | Begin there and use its resolved root. Never copy raw override text |
| Missing, ambiguous, invalid or repeated override | Follow the resolver’s residence fallback and surface its warning if supplied |
| Archived task | Follow the archive wrapper to the same home |
| Real orphan or terminal project that reports to itself | Eligible. No enclosing area is required |
| Effective inbox, synthetic bucket, hub, missing target or irreconcilable chain | Refuse the new filing with a specific reason and a move or repair instruction. No writes |

Apply the inbox exclusion to the **result**. An inbox task with a valid override to a real project can file. A resolved inbox with no usable override needs triage. This narrows the old ability to choose any existing topic from an inbox. Preserve the established depth and cycle bounds. If a broken chain yields a project that fails the self-root test, report the problem instead of guessing. A same-batch move that changes the answer’s home must resolve against the final intended location or be refused with “move first, then file” until that is supported. Today `capture/plan.rs:639–640` stages filing before other items.

Validate the target path as a real area or project using the same resolver and check `resolve_note(path).root_parent == path_string(path)` on new selections. The classifier in `capture_targets/home_roles.rs` and the validation in `gcal/root.rs:397–435` are precedents. The open-route menu excludes terminal projects and includes inboxes, so it is unsuitable as the validator. Encode a quoted wikilink via `notebooks/scan.rs::link_destination` and verify it resolves back to the intended path from the record. Keep the exact vault hub `root.md` separate from any record target (`decisions:vault-root-is-path-canonical`).

There are two implementation traps.

- `notebooks/snapshot.rs:552–557` skips top-level `done/`. Resolve the task with the disk-backed lookup, or supply its archive header explicitly. Use the album snapshot to validate the **destination**. Relying on the album snapshot alone breaks archived repairs.
- The resolver caches homes and note facts. `file_answer` retries after changes, and `records/cli.rs::album_read_dependencies` currently guards the album, member headers, directory and explicit preimages. Guard the additional ancestry inputs, override resolution, and path uniqueness as well. Recreate or refresh the resolver and index on retry. A fresh resolution under the write guard can catch newly ambiguous links. `--expect` checks the answer, so it cannot detect reparenting. Display the final resolved destination, and make a changed preview destination require review in interactive clients.

Keep `questions/file/record.rs::Planner::place` and `record_notes`. Match the answer link first and the precise `Answers [[note#^id]]` body link for recovery. Never infer identity from the title. Stage the root only on creation or a specifically validated repair. Preserve authored ask/title, choice between conflicting answers, body backlinks, signed detail deduplication, and the existing all-files rollback. A previously valid project that later becomes a leaf should remain readable with a warning on check. A missing or mistyped stored target needs explicit repair. Leave the already-filed predicate link-based, with field integrity checked by the record validator.

## How much album machinery should change?

| Option | Benefit | Cost or failure |
| --- | --- | --- |
| Infer or create a topic from the root | Small UI change | Retains two classifications, invents descriptions and keeps mutating the choice list. Contradicts the brief |
| Keep `area` and add an ordinary link | Fast transition with old area slices | Two values can drift. Plain links accept arbitrary destinations. Requires a policy for arealess projects |
| Broaden every `values: area` to projects | Reuses some code | Breaks the area-only guarantee, tree ordering, rules and clients for unrelated albums |
| Support one alternative typed identity | Validated direct entry and automatic filing, no duplicate record field | Requires registry, validation, navigation and client changes. My choice |

Keep `parent: "[[root]]"` on the album and `parent: "[[question]]"` on its records. Use the configured album stem throughout. A proposed fragment for the existing album is

```yaml
parent: "[[root]]"
index_facets: [root_parent, ask, answer]
record:
  noun: question
  dated_notes: true
  fields:
    root_parent:
      label: Root
      values: root
      required: true
      description: Use the task’s reporting root or choose the responsible area or root project for a standalone question.
    ask:
      required: true
      description: State the question in full.
    answer:
      description: Give the best current answer or leave it blank while unresolved.
```

Preserve surviving labels, descriptions and unrelated authored metadata during conversion. Remove `walk_by: topic`, the choices, `always_sets` and their `rules.set.area` together. `values: root` is a proposed field kind. A single helper should determine the album’s identity from its schema and exact parent. Require either the existing required scalar `area` of kind Area or one required scalar `root_parent` of kind Root, no list or default. Reject dual identity, a root kind off the vault root, and attempts to remove or weaken the active identity. Apply these checks only to typed identities, leaving similarly named plain-text fields alone. Continue to support other existing area fields under their existing rules.

- **Validation and editing.** Change `records/schema.rs` (parsing, fingerprint, wire kind and string storage), `records/area.rs` or a sibling shared validator, `records/{plan,check,show}.rs`, `albums/registry.rs::add_root_area_identity_findings` and `albums/update/{ops,plan,run}.rs`. Lock the active identity by its role. Reuse validated link inputs in generic create, update, batch, capture and completion (`capture_parse.rs`, `capture_complete/records.rs`, `completion/providers.rs`). Keep other choice rules intact. Deliver the typed Schema and Record Card controls and undo together per `decisions:card-editors-cover-authored-type-fields` and `decisions:album-fields-carry-descriptions`.
- **Walk and index are independent.** Default an omitted walk to the chosen identity with origin `root_default`. Preserve `walk_by: false` and explicit Choices walks. For Root, group by canonical target, order occupied groups by case-folded root stem then full path, retain existing title ordering inside, and put unresolved rows last. Reuse group heads for exact project navigation. Update `albums/mod.rs:291–319`, `albums/{walk,grouping,sync}.rs`, `records/cli.rs::walk_membership_changed`, show and capture so neighbor edits and group jumps agree. Removing the sole Choices field makes the stored index flat (`albums/grouping.rs:203–216`). The proposed third facet keeps Root visible. Adding `index_group_by: root_parent` today would warn. Leave index headings and tracks Choices-only for this change.
- **Keep Area Cards useful.** For the new identity, derive the one area of a linked root at report time using `areas/report.rs::nearest_area` on the linked note’s current home. Direct area links count there. A project contributes once to its nearest eligible area, never all ancestors. Keep `slices[]` as actual area paths, `sum(count) + needs_area == records` and `--root` as structural filtering. Distinguish a valid orphan with no area from an invalid link in diagnostics. The four proposed mappings would still yield one `dev` slice of four and three walk groups. Today `albums/report.rs::compute_area_slices` returns all rows as needing an area without the literal field. Keep the Root Card, render-time Area Card slices, existing catalog ownership and `bob albums create root` behavior. Project Card slices are optional later work.

## Filing surfaces and the hidden capture failure

**CLI.** Simplify `questions/album.rs::check_fields` to validate the selected identity plus scalar ask and answer. Remove new-topic planning, sorting and schema writes from the new path. `bob questions file NOTE:ID` should reuse the answer without changing the checkbox. Return a versioned filing form carrying `root: {link, note, title, kind, source}`, with source `task` or `record`, alongside the existing answer, difference, record preview, missing fields and files. An unusable root is an actionable filing error, never a request to create a topic. Keep `--expect`, title collision handling and details. Once converted, retire `file -t/--topic`, `-D/--topic-description` and `topic::` with a clear diagnostic for stale input, including `topic::bob` before the parser treats a word like `std::fs` as prose. Keep `questions list -t`. Update `questions/check.rs::repair_command`, refusals, catalog search terms, CLI help, grammar revision (currently 62), `docs/questions.md`, guide, capture and JSON contracts.

**Obsidian.** `bob-ledger-tools/src/249zi-plugin-answer-card-model.js:59–64` rejects a reply without both `topics` and `new_topic`. `249zj` blocks Enter without a selection. Replace that branch and `249zk`’s picker, description, saved draft state and focus handling with a read-only Root line. Keep answer review, who/when, edits, digest guard, title conflict, Esc and held-key protection. Keep `249zl`’s API and `271l`’s Agent Card integration. Preserve Mail → Answer → Took → file → close. A later close failure can leave a linked open task and must be safe to retry (`bob-plugins/docs/question-tasks.md`).

**Capture.** Deleting topic alone strands a ready answer. `capture/question_answer.rs::DraftQuestions::file` stages only items with answer bullets. The bare `!note:id` reaches the final gate, which can now return `ready: true` with zero missing fields. `questions/draft.rs::DraftEdit::new` then has no slot, returns no edit, and Mac Return resubmits a refusal. The gate must remain a validator for incidental closures, including counted closes, subtasks, relations, offers and `agents accept` (`questions/close.rs`, `capture/question_close.rs`, `agents/accept.rs:303`).

I would retain explicit acceptance for one saved question. For a bare direct close with an existing unfiled, ready answer, **have Bob offer one confirmation edit**. A proposed `- file:: <answer-digest-prefix>` bullet means “file the answer I reviewed.” Bob supplies the prefix and checks it through `FileInput.expect` in `DraftFiling::plan`. A stale answer forces rereview. Mac users need only confirm. The CLI can print the ready-to-paste edit. Mac can label the action “Review answer”, show the signed answer and Root, then submit the edited draft on a separate Return. The CLI also has `bob questions file NOTE:ID`. This small syntax addition is discretionary. Reusing a blank `- answer::` is cheaper and already activates the filing path, but `given` treats it as omitted and `DraftFiling` currently sets `expect: None`. A change between preview and submission could accept a different answer. Copying the old text back could overwrite it.

For unanswered tasks keep the `answer::` edit. Preserve `title::` and details, the one-filing limit, aggregate refusal, agent refusal and staged record plus Done transaction. Implement grammar, menus and edit generation in Rust (`capture_language/question_answer.rs`, `capture_complete/question_answer.rs`, `questions/draft.rs`). Update `CaptureCore/CaptureQuestionClose.swift` and `CaptureQuestionPresentation.swift`, `CapturePanelModel.swift` and fixtures for root display, signer, confirmation, errors and undo. Swift should apply Bob’s byte ranges and never infer roots (`decisions:mac-capture-is-a-thin-client`).

## Migration and proof

1. **Ship readers first.** Support the old topic album and the new identity during a bounded transition, selected by validated schema. Advertise the new album capability and distinguish the new form within both `questions file` and capture responses. Keep unrelated question outputs unchanged. Upgrade the plugin and Mac client to handle both forms. Fail closed on unknown shapes. Add a synthetic root-project question probe to `scripts/dev/bob-host-currency`. Its current `root-albums` probe tests area behavior only. Verify every writer and installed client before converting data. Mark CLI, grammar and JSON breaks with `!` under the normal release train.
2. **Prepare one reviewed conversion.** `albums/update/ops.rs` locks the identity and `docs/records.md` only permits removal of empty, unreferenced fields. Choice rules materialize the old area (`decisions:album-choice-field-rules`). Build a narrow, dry-run-first conversion using existing guarded write primitives. Inventory the configured album, every direct record, backlinks and reverse answer links including archives. Flag conflicts, multiple matches and missing evidence. Propose mappings like the table above and require review for the standalone record. Show changed subject labels. Preserve a reversible copy of the original schema and records. Keep differing old subjects searchable in short body notes through the supported record writer, previewed in the same conversion. Never forge an answer or its author. Audit any Bases, templates and saved queries for references to old keys. I did not inspect those consumers in the vault.
3. **Cut over together under separate vault authorization.** Validate the converted album and records in memory. Guard the schema, folder set, record bytes and task roots. Stage the schema, fields, index and walk changes together, with rollback on any failure. Preserve filenames, backlinks, dates, authored bodies and unrelated keys. Use album sync alone for generated tracks (`decisions:album-tracks-are-stored-projections`). Check counts, round-trip links, clean album/record/question checks, same result on a second dry run and rollback on a scratch copy. Restore data before downgrading clients. Remove the legacy branch after adoption. No live conversion is part of this research.

### Tests that should decide readiness

- Extend `tests/cli/question_{filing,closing,drafts,queue}.rs` and `src/native/questions/file/tests.rs` for the root table, stale ancestry, stale digest, explicit refusal under an agent identity, cancellation, archive repair, idempotent refile, answer disagreement, lost link, title collision, queued IDs and injected failure after each write. Test bare close → confirmation → one record and Done. A bulk close with another unfiled question must write nothing.
- Use the four-row fixture for migration and `tests/cli/{albums,records}.rs` for mixed identities, no double counts, generic taskless entry, root correction, stale historical projects, deterministic walk and unchanged area-album behavior. Cross-check `241l`, `241yg`, `242t` and `242x` in Ledger Tools for slice indexing, schema selection, group jumps and Record Card validation. Test old and new protocol fixtures in the Answer Card and Mac panel, including stale previews, keyboard repeat and UTF-8 edits.
- Reuse a single snapshot, note index and resolver for validation and grouping. Avoid a vault scan per record or ordinary keystroke. The existing Athena measurements in `docs/develop/capture-performance.md:678–750` report 155.0 ms p95 for one form and 170.3 ms for filing preview. These are historical measurements on a busy host. Measure before and after on ordinary and question drafts against `decisions:capture-keystrokes-have-latency-budgets`, including the 150 ms Mac preview target and 20% regression gate.

**Evidence boundary.** I inspected bob-cli `72f190ee6`, bob-plugins `699a815a8`, bob-mac-capture `a9e58662e`, the decision records, Obsidian Help and read-only Dataview results. Rust paths above are relative to `src/native/` where abbreviated. Dataview reported unrelated ambiguous names. The migration must verify exact links through Bob. This is design research, with no implementation, live write, benchmark or client test run.

## Recommended solution

Adopt the task’s effective root at first filing. Keep Bryan’s answer review, show Root in the preview, and store one quoted `root_parent` link. Add the typed root option beside the existing area-only album contract, preserve area browsing by projection, and migrate only the question album after verifying all four records. This removes the classification decision from everyday closes while preserving the subject clues that the current tree cannot reconstruct.
