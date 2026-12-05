# Album choice descriptions: meaning at the point of choice

Independent research by **cdx**, 2026-12-05. This is a design recommendation, not an implementation or a live-vault migration. No other report or findings from this research swarm were consulted.

**Recommendation:** adopt one short, required description on each album choice, owned by the album schema. Keep choice keys stable. Present that description as a quiet introduction on its generated track and as useful second-line text wherever someone selects the choice. Extend the hierarchy work already landing in `bob-cli-uj`; do not invent another schema or rebuild its picker. Require descriptions when creating choices, diagnose missing ones in schema checks, and keep existing records usable when documentation is incomplete.

This is a good idea, especially for the blog’s editorial sections. Its success depends more on precise wording, disciplined rollout, and readable menus than on making the YAML stricter. A description should answer **“When does this choice fit?”** Merely expanding the label into a sentence creates upkeep without improving classification.

## 1. What I verified

### Source and runtime snapshot

The checked-out CLI was `c0a0c24dbfd7ccd112b9f9cd26b7f7abc5b4b436`; the opened plugin checkout was `13b93e73975852be1b9bc1bcd2f20e068db4f3ef`; the opened Mac app checkout was `52cc0e31a9827743175c4a1aed2575a8bb910c72`. Source contains several already-landed subtrack phases. The installed `bob` reported `0.6.0`, and its album JSON advertised `album_tracks_v1` but **not** `album_subtracks_v1`. Therefore “implemented on master,” “installed on this host,” and “applied to the vault” are different states.

I used read-only `bob query` and `bob albums list -f json`, plus audited reads of `bob-cli-uj` and `plan:202612/album_subtracks.md`. No vault file, plugin, production code, or epic state was changed. The queries emitted existing ambiguous-link warnings; the album report returned `ok: true`. I did not run the apps or claim visual/accessibility/performance acceptance.

### Actual migration size

The report and Dataview inventory agree on **8 albums, 17 choice fields, and 83 choices**. All observed choice declarations were scalar labels; none included a description. The report covers 302 source records. Tracks are excluded from the record query.

| Album | Choice fields | Choices | Records |
| --- | --- | ---: | ---: |
| `adventures` | status, category, slot, setting | 21 | 28 |
| `eat` | status, category | 12 | 107 |
| `movies` | status, verdict | 6 | 13 |
| `podcasts` | status | 3 | 15 |
| `sase_blog_zettel` | status, section | 21 | 68 |
| `subscriptions` | status, cadence, pricing | 10 | 28 |
| `tv` | status, verdict | 8 | 23 |
| `word_of_the_day` | status | 2 | 20 |

`adventures.slot` is a **list-valued choice field**. Descriptions must cover it even though `uj` deliberately restricts *hierarchies* to single-value fields. Free-text fields with suggestions, such as podcast category and subscription category, are not declared choice catalogs and are outside this migration.

Two especially useful distinctions emerged:

- The blog has **68 Seed records and zero records in every other status**. Descriptions of Draft, Ready, Placed, Later, and Cut are proposed workflow definitions, not facts established by usage. All 23 TV records are To watch, so TV completion semantics also need an editorial decision.
- Stored keys are not reliable English definitions. Blog `plan` is now labeled **Artifacts**, and `project` is **Agent Workbench**. The earlier subtrack plan mentions `tools`, but the live schema no longer declares it. Descriptions and migration must target current `(album, field, key)` identities, with current labels and source notes as evidence. Never recreate `tools` from an old plan.

For example, the `plan` records include artifact links, audited artifact reads, beads, and scalable plans; `project` includes tool-run evidence, workspaces, compute scheduling, commit tags, and host-owned completion. Appendix A uses those observed meanings.

### Existing implementation seams

| Concern | Observed implementation | Consequence |
| --- | --- | --- |
| Canonical choices | `RecordChoice { value, label, parent }` in `records/schema.rs` | Add description here, once, then propagate it. |
| YAML | Scalar label or `{label, parent}`; unknown mapping keys rejected | Merely writing descriptions to today’s vault is unsafe for older readers. |
| Reports | `RecordField::schema_json` supplies album reports and `records show` | One addition can serve Schema Card and Record Card. |
| Schema writes | `albums/update/{protocol,ops,spans,plan,run}.rs` handle previews, fingerprints, mutations, inverse ops | Editing a description must use the guarded transaction path and round-trip through Undo. |
| Mapping compaction | `set_choice_entry` emits a scalar when `parent` is absent | Must change: clearing parent or changing label must never discard a description. |
| Capture | `choice_suggestions` produces key/label matches; nested rows use `detail` for breadcrumbs | Add a distinct description property; do not overwrite or concatenate away breadcrumbs. |
| Native menu | `.recordValue` uses `detail` as `secondaryText`; `CompletionRow` middle-truncates that line to 46 characters in a 430pt menu | Descriptions need prose layout, not the path-shortening renderer. |
| Track card | Local-first model, stored header ownership, separate tally/provenance line | Add an introduction without replacing counts or refresh state. |

These observations come from the source links in §8. The active epic is still changing some of these files; an implementer must recheck the current heads.

## 2. Critique and explicit requirement adjustments

I would retain the goal and adjust its interpretation in six places.

1. **Require documented authoring, not universal read failure.** Missing help text should prevent creating an undocumented choice and fail the relevant authoring/check gate. It should not make a valid stored value disappear, prevent capturing against an existing choice, or cause generated pages to be deleted. A missing description is a schema-quality defect, not a record-value defect. This is a deliberate adjustment to a possible “hard-reject every old scalar choice everywhere” reading of the request.
2. **Make one concise description sufficient.** Start with one plain-text sentence, usually 60–160 characters. Use a generous 320-character authoring cap, plus a soft length hint, as an initial design choice to validate. Do not add separate tooltip, subtitle, long explanation, example, or AI-generated-summary fields. Longer documentation can remain in album prose.
3. **Keep metadata separate from behavior.** Descriptions explain meaning; they do not enforce lifecycle transitions, change matching, select defaults, alter billing rules, or define child membership. Do not silently introduce a workflow engine to make the prose “true.”
4. **Require descriptions for every declared choice, including unused and list choices.** Avoid tying coverage to track generation: a choice still needs guidance with `tracks: false`. Do not force descriptions onto arbitrary suggested free text.
5. **Do not force an essay into every compact chip.** Menus should visibly show descriptions; Track Cards should show the full description. Read-only chips can remain compact, with a deliberate focus/selection detail area in schema browsing. A tooltip alone is insufficient for either required surface.
6. **Limit redesign to the surfaces that need room.** Improve choice rows and their editor rather than redesigning the entire capture panel. Preserve the hierarchy, digit shortcuts, selection, capture insertion, Escape behavior, and arrangement system being built in `uj`.

The risk is false precision. For example, “Ready means fact-checked and publication-approved” would invent a process unsupported by the vault. Similarly, a definition of TV Watched as “every episode ever produced” would impose a rule that may not match how Bryan watches shows. Appendix A proposes modest definitions and explicitly identifies the important unresolved meanings.

Two alternatives are weaker here. Optional descriptions would preserve today’s ambiguity indefinitely. Putting descriptions only on track notes would exclude choices without tracks and create an edit location that Bob’s generator cannot safely own. The canonical schema is the natural home.

## 3. Data, validation, and write contract

### One canonical shape

Extend `uj`’s mapping form:

```yaml
record:
  fields:
    section:
      required: true
      values:
        what:
          label: 🧱 What is SASE?
          description: Explain SASE’s purpose and overall shape, introducing the abstractions developed below.
        macros:
          label: 📜 Prompt language (macros)
          description: How prompt syntax, macros, and composition express agent intent and control flow.
          parent: what
```

The **key remains the stored value**. A record continues to contain `section: macros`. Description edits do not rename files or choices, reparent anything, change counts, rewrite records, or change capture syntax. Every choice owns its description; children do not inherit a parent’s prose. Parent descriptions can summarize a broad topic while a child explains its narrower topic.

Use `description: Option<String>` internally for compatibility and recovery, but validate new authoring as required. Accept a YAML string, including a folded scalar, and normalize presentation to one paragraph. Reject blank/whitespace-only and non-string values in authoring. Bound input length and handle Unicode by characters, not byte length. Normalize line breaks consistently for display/fingerprinting; avoid silently changing punctuation or meaningful internal spaces. No HTML, embeds, execution, or Markdown interpretation. Escape text in generated Markdown and use DOM `textContent` in plugins.

The only authoritative editable copy is `record.fields.<field>.values.<key>.description`. Generated copies in track Markdown and report JSON are projections, not new stores of user intent. Do not introduce a global status-description catalog: “Liked” in food and “Liked” in film can legitimately differ.

### Distinguish absence from breakage

| Situation | Recommended behavior |
| --- | --- |
| Legacy scalar choice / absent description on read | Preserve value, label, order, and parent semantics; report the exact missing-description path. |
| Missing description in a new choice, initial `field.add` choice, or album schema being created | Refuse authoring with an actionable field/choice diagnostic. |
| Explicit `choice.set.description` blank, null, or wrong type | Refuse; normal UI offers no Unset action. |
| Legacy choice moved, reparented, or relabeled without a description payload | Preserve it and retain its finding; do not make `uj`’s parent-only pilot repair every description first. |
| Hand-edited non-string description | Surface a local metadata diagnostic and fall back to label-only presentation; do not reinterpret the key or erase the track. |
| Existing record uses a real choice with missing metadata | Continue normal record validation and capture. |
| Description alone changes | Revalidate schema preview, refresh affected projections/caches, keep record validity and identity unchanged. |

Use explicit findings such as `album_choice_description_missing` and `album_choice_description_invalid`, with `key_path`, source line where available, and an “Edit description”/source-jump destination. Missing descriptions may initially be migration warnings; after the backfill, make them check failures. Crucially, keep this quality status separate from the current `schemaInvalid` flag that disables usable schema views. A failing description check must not make an entire album unusable.

This is how “required” remains enforceable without punishing the act of capturing a record. A normal UI user cannot create an undocumented choice; hand YAML edits are caught by checks; readers remain resilient.

### Existing operations, extended

Proposed examples, all through the existing fingerprint-guarded v1 envelope:

```json
{"op":"choice.set","field":"section","value":"macros","set":{"description":"How prompt syntax, macros, and composition express agent intent and control flow."}}
```

```json
{"op":"choice.add","field":"status","label":"Ready","emoji":"✅","description":"The zettel is clear enough to use in the post and awaits placement."}
```

`field.add.choices[]` must take the same required description, and album creation/import validation must cover initial choices too. Omitting description from an edit means **preserve**, not clear. Reorders move the whole entry. Parent removal keeps mapping form whenever a description remains. Removing/restoring a choice or field carries description through inverse operations. The span writer must preserve comments, unrelated entries, order, line endings, and surrounding body bytes.

Undo of a migration from a legacy scalar needs special care: it may legitimately restore the exact old missing-description state. Use an explicit restoration/preimage path, as existing inverses already do; do not weaken normal `choice.add` validation to make Undo work. Test both semantic restoration and byte restoration where the editor promises the latter.

Include the normalized description in schema fingerprints. Otherwise a concurrent description edit can be silently overwritten by a preview that still looks current. Preserve old fingerprints when description is absent, using a tagged representation for present metadata so `(parent, description)` cannot collide. Track content hashes also change when prose changes; existing Bob-written tracks become stale and regenerate, while hand-edited tracks remain protected. Do not bump the track trailer version merely because a new paragraph is rendered unless the ownership contract actually changes.

### Reports and completion

Add `description` to each schema choice in album JSON and `records show`. Add it as a separate optional property on capture `RecordValueCandidate`, and carry it through internal `SuggestedValue`, serialization, and native decoding. Preserve existing `detail` as the outline breadcrumb:

```json
{
  "value": "macros",
  "display": "📜 Prompt language (macros)",
  "detail": "in 🧱 What is SASE?",
  "description": "How prompt syntax, macros, and composition express agent intent and control flow."
}
```

This excerpt omits the existing replacement/cursor/continuation fields: those stay unchanged. Completion still inserts only Bob’s exact replacement. Neither description nor breadcrumb becomes capture text. Preserve matching on the choice’s own key and label in this first version; searching all descriptions is a separate ranking change, with its own predictability and latency costs.

Advertise an additive capability such as `album_choice_descriptions_v1`. Clients decode the new optional field and tolerate old results. Description authoring is capability-gated; unsupported Bob produces an update instruction, never a partial save. The stricter create/add acceptance is a CLI/JSON contract break even though response fields are additive: mark the enforcement change with `!` under the release policy.

## 4. Visual and interaction design

### Track Card: a useful introduction

Keep the existing identity, album hue, tree crumbs, cabinets, and rail. Insert a full-width, left-aligned description directly below the title and above the existing tally/provenance row. Use normal reading typography, a quiet foreground with adequate contrast, about 1.45 line height, and a sensible maximum reading measure. Avoid a second shaded box, quotation marks, italic text, or another icon. The description is the page’s introduction, not a warning or a quotation.

Schematic, not a tested screenshot:

```text
  📜  TRACK · SASE Blog Zettel · Section · What is SASE?
      Prompt language (macros)

      How prompt syntax, macros, and composition express
      agent intent and control flow.

      6 zettels · 🌱 6 Seed                       Generated
      ▸ Records                                      6
      ▸ Tracks
      ‹ previous          ↑ What is SASE?           next ›
```

Keep statistics visually subordinate to meaning, but do not hide them. Show the description on empty tracks too; explain separately that no records match yet. A missing legacy description shows a modest repair affordance when authoring is available, not invented filler.

For reliable cold rendering, project the description into a Bob-owned track frontmatter field and render the same text as a paragraph in the stored `[!track]` header. The card can read its own cached frontmatter immediately; Source mode, plugin-off views, and exports still receive prose in the stored body. Teach the header recognizer/managed-key inventory to own this exact extension. The card hides the stored introduction only after successfully rendering its replacement.

Treat that introduction as part of the **stored snapshot**: do not silently pair a fresh album description with an old chapter body. The report’s stale state can request the normal sync; painting still never writes or spawns Bob. If an owner’s raw description is invalid, retain/omit text conservatively and show the diagnostic without destructive reconciliation.

With subtracks, render a child’s description once beneath its child section heading and navigation/meta line in a parent chapter, before the child’s records. Derive it from the album schema, never by opening a generated child track. This makes an entire chapter readable outside Obsidian. A description edit can therefore stale both the choice’s own page and ancestor chapters. It still changes no membership. Full album PDF-edition group introductions are a useful follow-on, not required to change `uj.6`’s edition implementation in this first delivery.

### Choice menus: label, meaning, ancestry

Use a consistent row anatomy across native capture and Obsidian record/parent pickers:

```text
  Section                                         15 choices
  [ Filter by name…                                        ]

  3   📜 Prompt language (macros)                          6
      How prompt syntax, macros, and composition express
      agent intent and control flow.
      in 🧱 What is SASE?

  4   🤖 Agent CLIs                                        4
      How SASE wraps agent CLIs and manages providers,
      updates, failures, and usage.
      in 🧱 What is SASE?

  ↑ ↓ move     Enter choose     Esc cancel
```

Hierarchy controls stay as designed by `uj`; the sketch shows a filtered list where ancestry matters. In an unfiltered indented tree, avoid redundantly repeating the same ancestors on every row. When filtering removes the surrounding tree, show the breadcrumb so the result stands on its own.

For capture, start with a viewport-aware menu width of approximately **520–600 logical pixels**, capped by available screen width, rather than today’s fixed 430pt. This is a prototype target, not a measured optimum. Show the description under every visible choice, normally within two lines. Keep row geometry stable during arrow movement; use a reserved detail area to reveal the selected description in full if it was clipped. On narrow surfaces, wrap naturally and keep the selected detail in the same column; no mandatory side pane or horizontal scrolling. Font enlargement must not turn guidance into inaccessible ellipses.

Do not send description prose through `middleTruncatedPath`. Native `CompletionRowContent` can use a distinct description property or a clearly separate prose slot; the current `detailText` support is useful infrastructure, but its semantics must not conflate breadcrumbs with explanation. Keep the highlighted item in view as row heights change, preserve the draft caret, and avoid resizing the whole panel on every arrow press. If a detail footer needs more height at large text sizes, size it once for that result set, not on each selection.

Menu actions must remain predictable: moving focus does not commit, Enter follows the surface’s existing choice-insertion behavior, and Escape closes the menu before closing its containing editor. There must be no new interactive links/buttons nested inside a listbox option. Editing a definition belongs to the schema editor, outside the option. In a multi-select field, descriptions accompany each choice while existing selection toggling remains unchanged.

WAI-ARIA’s listbox guidance warns that option contents are exposed as strings and that interactive descendants are unsupported. It also warns against very long option names. Keep the label as the accessible name and associate a short description separately; test actual announcements instead of assuming that visible text is read. [W3C Listbox Pattern](https://www.w3.org/WAI/ARIA/apg/patterns/listbox/)

For an editable web picker, preserve the combobox’s focus, expanded state, active descendant, and explicit acceptance model; a popup may be a listbox or tree, so the hierarchy work need not be discarded. [W3C Combobox Pattern](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/)

The short-sentence constraint is also supported by GOV.UK’s option-hint guidance: lengthy hints are costly when read at each interaction. This is guidance for the copy, not a recommendation to replace these established pickers with radio buttons. [GOV.UK radio item hints](https://design-system.service.gov.uk/components/radios/#radio-items-with-hints)

### Album schema editor: definition alongside identity

This surface edits a definition rather than simply choosing a value. Keep `uj`’s tree/list and selection as the left/main structure. Show the selected choice’s description in an always-visible detail region, then use the existing choice-edit stage for editing it:

```text
  Edit choice                                       Section
  [📜] [Prompt language (macros)                           ]
  Parent   [🧱 What is SASE?                            ▾ ]

  Description *
  [How prompt syntax, macros, and composition express      ]
  [agent intent and control flow.                         ]
  Help someone decide when to choose this value.

  Preview
  📜 Prompt language (macros)
  How prompt syntax, macros, and composition express…

  Saved value: macros                    Cancel    Save ⏎
```

A two-row text area gives the sentence room. Show a quiet length hint only near the proposed limit; provide an inline required error after leaving the field or attempting Save, not an angry banner on an untouched blank new row. Each initial choice in a new field also needs its own description input. Preserve drafts/caret while previews refresh, and preserve pending reorder operations.

Use a responsive split view only when the editor is wide enough; at roughly phone width, stack the selected detail below the tree. Avoid forcing a permanent inspector sidebar into all album browsing. The schema browser may keep compact chips/tree labels with a focused detail area; the actual value picker must visibly show each offered choice’s meaning.

## 5. Coordination with `bob-cli-uj`

**Some coordination is necessary, but a dependency on the entire epic is excessive.** The overlap is semantic, not just textual: both changes extend the same mapping, rewrite the same choice entries, render the same track header/chapter, and change the same pickers.

At the audited read, `uj.1`, `.2`, `.3`, `.7`, and `.8` were closed. `.4`, `.5`, `.6`, `.9`, `.10`, `.11`, and `.12` were in progress. These are observations, not a promise of their state when implementation begins. The plan’s pilot explicitly expects its new `parent:` metadata to be written only after hosts support it.

| Description work | Parallel work now | Narrow dependency / coordination |
| --- | --- | --- |
| Copy inventory and wording | All 83 descriptions, review criteria, fixtures | Refresh live schema before applying; no code dependency. |
| Schema/read/write support | Extend the already-landed `uj.1/.2` contracts | Confirm mapping preservation, compaction, inverses, and fingerprint semantics once with the epic owner. No whole-epic wait. |
| Capture description JSON and Mac row | Build on closed `uj.7` breadcrumb contract | Preserve `detail`; develop and test the distinct description independently. |
| Stored track descriptions | Design fixtures and projection API now | Integrate after `.4`’s chapter renderer lands; add descriptions to its child-section path instead of writing a competing renderer. |
| Track Card description layout | Prototype with synthetic models now | Integrate onto `.9`’s actual card/crumb/header changes. |
| Schema/Record Card described choices | Prepare copy/row models and isolated fixtures now | Integrate onto `.11`’s actual tree and parent-picker implementation. |
| Vault backfill, other seven albums | Prepare patches immediately; dry-run after compatible binaries | Wait for remaining `.4/.5/.6` live-vault zero-change baseline proofs, or an explicit coordinated rebase/reproof. No dependency on `.12`’s blog-only edit after that. |
| Blog backfill | Prepare by stable key now | Serialize its actual apply with `.12` on `sase_blog_zettel.md`; retain fresh parents and labels. |

A practical agreement should cover five facts: `description` is a sibling of `label` and `parent`; `detail` remains breadcrumbs; clearing parent retains metadata; the two live-vault writers schedule nonoverlapping blog edits; and the first live description write preserves `uj`’s remaining zero-change proof window. The description effort should own its new field, validation, copy, and display adapters; `uj` should retain ownership of hierarchy semantics.

Do not add a blanket dependency on `bob-cli-uj`, reopen its completed phases, or require `.5/.6/.10` to finish just to carry text. A phase-specific wait is justified only for the actual shared renderer/picker changes. If those phases have landed by implementation time, the coordination reduces to using their current contracts and regression tests.

**A second live-vault dependency matters:** the approved `uj` plan asks its pre-pilot CLI phases to prove that `bob albums sync -d` causes zero changes on the still-flat live vault. A description backfill changes generated bytes, and an in-flight phase may run a build from before description support even after installed binaries have upgraded. Therefore do not start even the other seven albums’ live migration until the outstanding `.4/.5/.6` baseline proofs have completed, unless their owners explicitly rebase to description-aware code and establish the new baseline. Preparing copy, code, fixtures, and patches stays parallel. This is a short shared-data barrier, not a dependency on all of `uj` or its plugin phases.

For the live blog file, a fresh fingerprint and normal vault lock prevent overwrites, but they do not eliminate editorial conflict. Fetch the latest schema, patch only descriptions, preview once, and abort on stale expectations. Refresh/review rather than auto-retrying a stale migration. The two changes commute semantically if both preserve the full choice mapping. Their code does **not** automatically commute today because parent clearing compacts the entry.

No messages to other researchers or epic workers were sent during this independent research. The handoff agreement above is a recommendation for implementation, not coordination claimed as completed.

## 6. Rollout and acceptance

### Safe order

1. Land reader/report support, preserving old scalar input, together with all description-preserving writer paths and fixtures. New authoring UI and normal create/add operations require descriptions; legacy missing metadata remains usable and diagnosable.
2. Land client display and editor changes on top of the applicable `uj` UI phases. Advertise/check capability instead of comparing version strings. Mac optional decoding and unchanged record insertion preserve mixed-version operation before migration.
3. Ensure every vault-consuming/writing installation on apollo, athena, and Mac supports the new key. This includes scheduled Bob jobs and any retained executable path used by a plugin. A newer plugin alone is not enough. Use the scheduled release train; do not force version/changelog changes. Unknown description keys cause old parsers to reject the album, so **no live backfill before this gate**.
4. Confirm the remaining `uj` pre-pilot live-vault zero-change proofs are complete (or deliberately rebased and re-established), then re-enumerate the current vault. The baseline is 83, but neither that number nor the section list should be hard-coded as permanent. Join reviewed copy by `(album, field, choice)`; report additions/removals/label changes for review. Preserve every current parent, key, label, order, default, and record value.
5. Apply one previewed, fingerprint-guarded envelope per album. For the blog, coordinate the actual write slot with the hierarchy pilot. Keep a reversible source/preimage or inverse envelope and record before/after coverage; do not migrate via a whole-frontmatter serializer. A resumed run skips already-correct descriptions.
6. Run explicit album sync, review edited/protected tracks, and repeat sync to prove a no-op. Descriptions absent on protected hand-edited tracks remain a named migration exception requiring the existing restore flow, not forced replacement.
7. Require zero missing/invalid descriptions in the schema-quality check. Keep recovery reads tolerant thereafter. Verify the exact source values, parent relations, record counts, and other schema semantics did not change.

Once a description-bearing vault is synced, downgrading to an old Bob is not a safe rollback. Prefer forward fixes. If reversal is necessary, use a supported writer and reviewed inverse patches without disturbing the hierarchy; do not simply install an older binary against the new schema.

### Tests that earn confidence

| Area | Necessary evidence |
| --- | --- |
| Parser/read compatibility | Scalar and mapping forms; nested and list choices; Unicode; folded text; absent/blank/null/non-string descriptions; field-local diagnostics. |
| Writes and Undo | Add, label/emoji edit, description edit, parent clear/set, reorder, field remove/restore, choice remove/restore; comments and unrelated bytes preserved; migration Undo restores old scalar form. |
| Concurrency | A description change invalidates an old preview; a concurrent parent-only edit is retained after explicit refresh; no silent rebase. |
| Projections | Empty and occupied leaf/parent tracks; child introduction in ancestor chapter; source/plugin-off presentation; stale refresh; edited-track protection; second sync unchanged. |
| Completion | Exact same replacement, offsets, continuation, key matching, and order; separate breadcrumb/description; list choice behavior; missing-field backward decoding. |
| UI | Light/dark, narrow/wide, long label and max description, 200% text, keyboard-only, VoiceOver and a web screen reader, IME, no caret jumps, no focus-triggered commit. |
| Vault migration | All current declarations covered; defaults, record values/counts, choice identity/order/parent relations unchanged; repeated migration idempotent. |
| Performance | Before/after completion lane measurements on Mac, no additional vault/track reads per keystroke, payload bounds and existing latest-wins behavior preserved. |

The governing capture budgets include local picker filtering at 16ms, type/name menu keystrokes at 50ms, picker first-open at 100ms, and no more than a 20% regression without an explicit decision. A description string carried from the already-parsed schema should add serialization/layout work only; do not fetch tracks or rebuild the vault to render it. Measure the applicable lane rather than asserting that text is free.

Mac UI changes require the repository’s macOS compile/CI gates and an exact-SHA green run; Linux-only checks cannot qualify them. Plugin changes must update source fragments/build outputs and use the normal protected deployment workflow. Visual targets in this report are proposals pending actual app testing.

## 7. Editorial standards for the backfill

Write the sentence from the chooser’s point of view. Prefer a concrete scope, state, or distinguishing condition. Avoid repeating the label, raw key, emoji, record count, hierarchy path, or “This choice is for…”. Do not hide an essential distinction at the end of a long sentence. Status descriptions should distinguish neighboring states; topical sections should describe what belongs there.

Keep record observations separate from proposed definitions. For ordinary categories the labels give strong evidence. For blog sections, use current claims as well as labels. For unused statuses, present the description as the intended convention and resolve material ambiguity before migration.

Three review decisions matter most:

- **Blog Ready vs Placed:** recommended interpretation is “usable prose, not yet integrated” versus “already integrated into the working post.” Merely assigning a section must not mark a zettel Placed; otherwise these fields duplicate each other.
- **TV Watched:** recommended interpretation allows finishing the intended season or series, rather than requiring every future episode. If Bryan means full-series completion only, change that sentence before backfill.
- **Subscription Variable:** verify that “amount is an estimate” matches existing subscription report semantics; descriptions must never change the financial calculation or imply guaranteed billing dates.

The drafts below are proposed migration content, not a claim that these conventions are already approved or that the vault was updated. Check them against fresh source notes before applying. The reported per-choice usage counts help prioritize review but do not prove the intended semantics.

## Appendix A. Proposed descriptions for all 83 observed choices

Each table is keyed by the stable stored value. Choice labels and usage counts are copied from the observed `bob albums list` report; description text is my proposal. Table order follows the reported declaration order. No description is inherited from a parent or shared through a global lookup.

### `adventures`

**`status`**.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `to_try` | 🔖 To try | 16 | An outing we want to try; no visit has been recorded yet. |
| `loved` | 😍 Loved | 2 | A standout outing we would eagerly repeat. |
| `liked` | 💚 Liked | 1 | An outing we enjoyed and would happily repeat. |
| `tried` | ✅ Tried | 9 | We have tried this outing but have not recorded a verdict. |
| `later` | ⏳ When older | 0 | Worth revisiting when Abby is older or ready for the activity. |
| `not_for_us` | 🚫 Not for us | 0 | An outing we have decided does not suit us. |

**`category`**.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `park` | 🛝 Parks & playgrounds | 7 | Outdoor play centered on a park, playground, or open play area. |
| `play` | 🎪 Play, sports & classes | 5 | Play spaces, sports, and classes where taking part is the main activity. |
| `animals` | 🦁 Animals & nature | 2 | Outings centered on wildlife, animals, plants, or exploring nature. |
| `books` | 📚 Libraries & bookstores | 4 | Library and bookstore visits, including story time and browsing. |
| `treats` | 🧋 Treats & eats | 1 | A snack, drink, or meal that is itself the outing. |
| `shops` | 🛒 Store adventures | 0 | A store visit where browsing or exploring is part of the fun. |
| `sights` | 🚂 Trains & sights | 2 | Trains, landmarks, and places where seeing or riding is the attraction. |
| `seasonal` | 🎃 Seasonal & events | 2 | Time-limited outings tied to a season, holiday, or scheduled event. |
| `home` | 🏠 At home | 5 | Activities we can enjoy at home without making a trip. |

**`slot`** — multiple values allowed.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `morning` | ☀️ Morning | 4 | A good fit for the earlier part of the day; combine with Daylight when useful. |
| `evening` | 🌙 Evening | 19 | A good fit for the later part of the day; it may still need daylight. |
| `daylight` | 🌤️ Daylight | 6 | Best while there is natural light, regardless of the time of day. |

**`setting`**.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `indoor` | 🏢 Indoor | 12 | The main activity takes place inside, with little dependence on outdoor conditions. |
| `outdoor` | 🌳 Outdoor | 11 | The main activity takes place outside, so weather matters. |
| `mixed` | 🌦️ Mixed | 4 | The outing includes meaningful indoor and outdoor portions. |

### `eat`

**`status`**.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `to_try` | 🔖 To try | 12 | A restaurant we want to visit but have not tried yet. |
| `liked` | 💚 Liked | 88 | A restaurant we enjoyed and would choose again. |
| `not_liked` | 🚫 Not liked | 7 | A restaurant we tried and would generally avoid repeating. |

**`category`**.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `coffee` | ☕ Coffee & treats | 16 | Coffee, tea, baked goods, desserts, and other treat-focused stops. |
| `breakfast` | 🥞 Breakfast & brunch | 18 | Places primarily chosen for breakfast or brunch. |
| `salad` | 🥗 Salads, bowls & juice | 9 | Salads, grain bowls, smoothies, and juice-focused meals or stops. |
| `sandwich` | 🥪 Subs & cheesesteaks | 8 | Subs, deli sandwiches, cheesesteaks, and similar handheld meals. |
| `burger` | 🍔 Burgers, dogs & wings | 12 | Burgers, hot dogs, and wings as the main reason to visit. |
| `pizza` | 🍕 Pizza & Italian | 8 | Pizza, pasta, and other Italian-focused meals. |
| `mexican` | 🌮 Mexican & Latin | 12 | Mexican and other Latin American food, including tacos and burritos. |
| `asian` | 🥢 Asian | 10 | Asian cuisines, including noodles, rice dishes, sushi, and curries. |
| `dinner` | 🥂 Dinner & drinks | 14 | Dinner or drinks destinations best remembered by the occasion rather than a cuisine. |

### `movies`

**`status`**.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `to_watch` | 🔖 To watch | 11 | A movie on the watchlist that has not been finished. |
| `watched` | ✅ Watched | 2 | A movie we have finished; record how it landed in Verdict. |

**`verdict`**.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `loved` | 😍 Loved | 1 | A favorite we would enthusiastically recommend or watch again. |
| `liked` | 💚 Liked | 0 | An enjoyable watch that we are glad we chose. |
| `meh` | 😐 Meh | 0 | A mixed or forgettable watch with little pull to revisit it. |
| `disliked` | 👎 Disliked | 0 | A watch we did not enjoy and would not recommend. |

### `podcasts`

**`status`**.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `to_try` | 🔖 To try | 0 | A podcast to sample before deciding whether to follow it. |
| `subscribed` | 🎧 Subscribed | 9 | A podcast we currently follow for new episodes. |
| `unsubscribed` | 🚫 Unsubscribed | 6 | A podcast we no longer follow, kept here for reference. |

### `sase_blog_zettel`

**`status`**.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `seed` | 🌱 Seed | 68 | A captured claim or idea that still needs development into usable prose. |
| `draft` | ✍️ Draft | 0 | Prose is taking shape, but the argument or wording still needs work. |
| `ready` | ✅ Ready | 0 | The zettel is clear enough to use in the post and awaits placement. |
| `placed` | 📌 Placed | 0 | The zettel has been incorporated into the working post. |
| `later` | ⏭️ Later | 0 | Keep the idea for future writing; it is outside this post’s current scope. |
| `cut` | ✂️ Cut | 0 | Deliberately excluded from this post, with the note retained for context. |

**`section`**.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `intro` | 🪝 Intro | 3 | Open the post with the motivation, origins, and stakes of building a software factory. |
| `what` | 🧱 What is SASE? | 6 | Explain SASE’s purpose and overall shape, introducing the abstractions developed below. |
| `macros` | 📜 Prompt language (macros) | 6 | How prompt syntax, macros, and composition express agent intent and control flow. |
| `the_agent_cli` | 🤖 Agent CLIs | 4 | How SASE wraps agent CLIs and manages providers, updates, failures, and usage. |
| `memory` | 🧠 Memory | 3 | How agents acquire project context through structured memory, skills, and audited reads. |
| `turn` | 🔁 Turn < Session < Clan < Tribe | 8 | How turns, sessions, and parallel groups organize agent work over time. |
| `gate` | 🚦 Gates | 4 | How durable decision points let people or rules choose when and how work continues. |
| `plan` | 🎨 Artifacts | 6 | How plans, beads, and other artifacts preserve intent, evidence, and relationships. |
| `project` | 🧰 Agent Workbench | 6 | How workspaces, tools, compute, and completion turn agent output into landed changes. |
| `automation` | ⚙️ Config, Plugins, and Services | 4 | How layered configuration, plugins, and services make repeatable work run automatically. |
| `how_i_use_sase` | 🔍 How I use SASE | 2 | Concrete examples of Bryan’s day-to-day workflows and how his use has evolved. |
| `not_ready` | 🛑 Why SASE is still NOT ready? | 1 | The limitations, complexity, and unresolved tradeoffs that keep SASE from being ready. |
| `slop` | 🗑️ What is "AI Slop"? | 2 | What counts as AI slop, how it appears in SASE, and ways to resist it. |
| `future` | 🔮 Future Work | 9 | Open questions and possible next steps, clearly separated from present capabilities. |
| `close` | 🏁 Conclusion | 4 | Bring the argument together, state the takeaway, and invite readers to respond. |

### `subscriptions`

**`status`**.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `to_cancel` | ✂️ To cancel | 0 | A commitment marked for cancellation, with cancellation still to be completed. |
| `to_decide` | 🤔 To decide | 9 | A commitment under review before deciding whether to keep or cancel it. |
| `active` | 💚 Active | 13 | A current commitment we intend to keep. |
| `cancelled` | 🚫 Cancelled | 6 | A commitment whose cancellation is recorded; retain it for history. |

**`cadence`**.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `monthly` | Monthly | 15 | Billed once per calendar month, normally twelve times a year. |
| `four_weekly` | Every 4 weeks | 1 | Billed every 28 days, roughly thirteen times a year rather than twelve. |
| `quarterly` | Quarterly | 0 | Billed every three calendar months, normally four times a year. |
| `yearly` | Yearly | 12 | Billed once per year. |

**`pricing`**.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `fixed` | 📌 Fixed | 24 | The recurring charge is normally a set amount for each billing period. |
| `variable` | 📈 Usage | 4 | The charge changes with usage or another variable basis; the amount is an estimate. |

### `tv`

**`status`**.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `to_watch` | 🔖 To watch | 23 | A show on the watchlist that we have not started. |
| `watching` | ▶️ Watching | 0 | A show we have started and intend to continue. |
| `watched` | ✅ Watched | 0 | Finished the viewing we intended, such as a season or the whole series. |
| `dropped` | 🚫 Dropped | 0 | Started the show and decided to stop before finishing. |

**`verdict`**.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `loved` | 😍 Loved | 0 | A favorite we would enthusiastically recommend or watch again. |
| `liked` | 💚 Liked | 0 | An enjoyable watch that we are glad we chose. |
| `meh` | 😐 Meh | 0 | A mixed or forgettable watch with little pull to revisit it. |
| `disliked` | 👎 Disliked | 0 | A watch we did not enjoy and would not recommend. |

### `word_of_the_day`

**`status`**.

| Key | Current label | Used | Proposed description |
| --- | --- | ---: | --- |
| `to_use` | 🔖 To use | 7 | A word to try using deliberately in conversation or writing. |
| `used` | 🗣️ Used | 13 | A word we have deliberately used; Used on records when. |

## 8. Evidence and source map

### Audited project context

- `bead:bob-cli-uj`, read with `sase bead read … -r …`: exact phase state and pilot decisions. [Epic page](https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-uj/README.md).
- `plan:202612/album_subtracks.md`, read through `sase artifact read`: `{label,parent}` contract, compaction behavior, hierarchy/tree picker design, chapter rendering, capture breadcrumb field, phase boundaries, and all-host rollout gate. This is shared input, not another report from this swarm.
- Governing memory read through `sase memory read`: `decisions:album-tracks-are-stored-projections`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, and `decisions:bob-cli-releases-ride-a-daily-train`. These require one projection writer, portable stored output, thin clients, measured capture costs, and normal release sequencing.

### CLI source at the investigated revision

- [Choice model, parser, schema JSON, and fingerprint](https://github.com/bobs-org/bob-cli/blob/c0a0c24dbfd7ccd112b9f9cd26b7f7abc5b4b436/src/native/records/schema.rs): `schema_json` around line 385, `RecordChoice` at 625, choice parser around 1384, semantic fingerprint around 520.
- [Update protocol](https://github.com/bobs-org/bob-cli/blob/c0a0c24dbfd7ccd112b9f9cd26b7f7abc5b4b436/src/native/albums/update/protocol.rs): `Op` and `ChoiceDraft`, allowed operation fields.
- [Choice mutation and compaction](https://github.com/bobs-org/bob-cli/blob/c0a0c24dbfd7ccd112b9f9cd26b7f7abc5b4b436/src/native/albums/update/ops.rs#L2327): `choice_yaml`, `set_choice_entry`, reorder helpers and parent-preserving tests.
- [Span writer](https://github.com/bobs-org/bob-cli/blob/c0a0c24dbfd7ccd112b9f9cd26b7f7abc5b4b436/src/native/albums/update/spans.rs): mapping-form preservation, source formatting and Undo tests.
- [Capture choice suggestions](https://github.com/bobs-org/bob-cli/blob/c0a0c24dbfd7ccd112b9f9cd26b7f7abc5b4b436/src/native/capture_complete/records.rs#L777), [candidate model](https://github.com/bobs-org/bob-cli/blob/c0a0c24dbfd7ccd112b9f9cd26b7f7abc5b4b436/src/native/capture_complete/model.rs#L305): own-key/label matching, outline ordering, `detail` breadcrumb.
- [Track rendering](https://github.com/bobs-org/bob-cli/blob/c0a0c24dbfd7ccd112b9f9cd26b7f7abc5b4b436/src/native/albums/track_render.rs), [track sync/report](https://github.com/bobs-org/bob-cli/blob/c0a0c24dbfd7ccd112b9f9cd26b7f7abc5b4b436/src/native/albums/tracks_sync.rs): stored header, ownership trailer, projection state and nested report data. The newer chapter work is still in progress at this snapshot.

### Clients at the investigated revisions

- [Track Card model](https://github.com/bobs-org/bob-plugins/blob/13b93e73975852be1b9bc1bcd2f20e068db4f3ef/plugins/bob-ledger-tools/src/249ze-track-card-model.js): mapping normalization, managed metadata, local-first identity, tally/provenance.
- [Track Card construction](https://github.com/bobs-org/bob-plugins/blob/13b93e73975852be1b9bc1bcd2f20e068db4f3ef/plugins/bob-ledger-tools/src/249zf1-track-card-build.js), [header ownership](https://github.com/bobs-org/bob-plugins/blob/13b93e73975852be1b9bc1bcd2f20e068db4f3ef/plugins/bob-ledger-tools/src/249zf0-track-card-header-region.js): insertion point and portable-header recognition.
- [Schema choice editing](https://github.com/bobs-org/bob-plugins/blob/13b93e73975852be1b9bc1bcd2f20e068db4f3ef/plugins/bob-ledger-tools/src/242c-plugin-album-schema-edit.js), [Record Card choices](https://github.com/bobs-org/bob-plugins/blob/13b93e73975852be1b9bc1bcd2f20e068db4f3ef/plugins/bob-ledger-tools/src/242o-plugin-record-card-dom.js): current label/emoji stage and label/count picker, before the in-progress hierarchy UI finishes.
- [Native completion row model](https://github.com/bobs-org/bob-mac-capture/blob/52cc0e31a9827743175c4a1aed2575a8bb910c72/Sources/CaptureCore/CompletionRowContent.swift#L1277), [native completion row view](https://github.com/bobs-org/bob-mac-capture/blob/52cc0e31a9827743175c4a1aed2575a8bb910c72/Sources/BobMacCapture/CapturePanelView.swift#L4440): breadcrumb placement, fixed width rationale, 46-character path truncation, and existing prose-detail slot.

### Reproducible vault reads

These commands are read-only and were run against the default vault. At migration time rerun them; this report’s numbers are a dated observation.

```sh
bob --version
bob albums list -f json
bob query --format markdown --query 'TABLE WITHOUT ID file.path AS Path, record AS Schema WHERE record SORT file.path ASC'
bob query --format markdown --query 'TABLE WITHOUT ID file.path AS Path, section AS Section, status AS Status, claim AS Claim FROM "sase_blog_zettel" WHERE !contains(file.path, "/tracks/") SORT section ASC'
```

The web sources linked in §4 supply accessibility and short-hint guidance. Pixel sizes, layout choices, validation boundaries, rollout grouping, and copy here are design recommendations inferred from the inspected system; they have not been user-tested.

## 9. Recommended solution

Build **one described-choice contract** on the mapping already introduced by `bob-cli-uj`: stable key, existing label and optional parent, plus one required authored description. Keep legacy reads resilient, enforce descriptions at creation and schema-quality checks, and preserve them through every mutation and inverse.

Show the description as the Track Card’s introduction and as visible prose in value-picking rows, with ancestry and statistics remaining separate. Carry it from the schema through Bob’s JSON; never infer it in clients or load tracks per keystroke. Extend the stored chapter/header output so the meaning also survives outside the plugin.

Start the contract, copy review, and native completion work in parallel now. Integrate the shared chapter renderer after `uj.4`, the Track Card after `.9`, and the hierarchy pickers after `.11`; serialize only the live blog edit with `.12`. Preserve the remaining `uj.4/.5/.6` live baseline proof window, and upgrade every vault consumer before backfilling all current choices. Use Appendix A as a complete first draft, with the few meaningful semantic decisions reviewed before apply.

This delivers the user’s actual benefit—knowing what a choice means exactly when choosing or reading it—without turning a missing sentence into a broken vault or forcing the whole feature to wait for an unrelated epic’s completion.
