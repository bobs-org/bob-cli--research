# One click from a Bob report to its SASE agent

*Design research for Bob · 17 December 2026 · cdx*

**Build it.** A report may still be on the reading list weeks after its author finished. At that point I want to answer “What did I ask, what did the agent do, and where can I follow up?” from the page I am reading. A small linked credit under the title does that. It deserves about as much visual weight as an author name.

The most important design choice is **whose page opens**. For a research swarm, open the lead who synthesized the answer. When a linker prepared the final edition, retain that edition’s immutable file reference separately. Linking to the last committer can take the reader to an agent whose entire job was placing illustrations.

## The experience

One synthetic example, with the same destination on both surfaces.

```text
OBSIDIAN                                      READING VIEW
╭────────────────────────────────────────────────────────╮
│  REF · Chat    Transport  /  Transit            Ready   │
│  Wayfinding at small stations                          │
│  SASE · research.7.final ↗       Dec 17, 2026          │
│  [ PDF ]  [ Listen ]                                   │
╰────────────────────────────────────────────────────────╯
   ↳ Read Wayfinding at small stations
```

```text
PDF                                            PAGE ONE

               Wayfinding at small stations
                 SASE · research.7.final ↗

   Contents
   1   What changed  · · · · · · · · · · · · · ·   1
   2   A field test  · · · · · · · · · · · · · ·   1
```

- **Obsidian.** Give the existing agent byline slot one real external anchor in Live Preview and Reading view. Use the source link’s color, a quiet separator, a semibold “SASE”, the agent name and an outward arrow. The whole credit is clickable. Keep the ordinary author, source and publication date if supplied. The mock date assumes a publication date. Keep PDF and Listen as actions. No extra banner, row of badges, hover fetch or new key binding.
- **Interaction.** Tab and Enter work, the focus ring is visible in both themes and forced colors, and the accessible name says “Open SASE agent research.7.final on github.com”. Expose the full name and destination on hover or focus. Use the native link menu for copy. Let the byline fold with the other details. At narrow widths wrap between facts, then middle-elide only the name, preserving the identifying suffix and arrow. A note without credit gets no gap. An old `agent:` remains plain text.
- **PDF.** Print the credit once, centered just below the title, using Bob’s existing sans face and `BobLinkInk` (#2F5E96). Keep the entire credit inside one link. Leave the table of contents, author, Listen card, bookmarks and page furniture alone. On paper, the label still gives a person a name to search. Allow at most one line. Measure it and shorten the middle if necessary.
- **Without the plugin.** Store a normal HTTPS URL in a flat text property. [Obsidian’s property guide](https://help.obsidian.md/properties) supports URLs there and explains why a Markdown link label would remain literal. The raw note and native properties therefore retain the destination. Do not insert a generated paragraph between the H1 and the reading-task embed or into the highlights region. If Properties are hidden the fallback requires revealing them.

## What the current system actually does

I used the task at `bob.md#^link-ref-note-to-agent`, the decisions roster, the active `sase-1yx` epic and phase 8, and its approved `plan:202612/bob_loop_umbrella.md`. Implementation observations below refer to the listed revisions. All examples are fixtures.

| Evidence | Design consequence |
|---|---|
| `bob-cli` at `350b046b`, `bob ref create -h` and `src/native/highlights_ref/create.rs::command` | `-a` is audio and `-A` is author. Reusing either breaks real commands. The ordinary external Markdown route defaults to `chat`. |
| `src/native/ref_library/{mod,identity,row}.rs` | `agent-report` is inferred from folder/type. `source_url` and `url` feed identity and deduplication. `research_ref` derives from a legacy path. None proves authorship or identifies a frozen edition. |
| `bob-plugins` at `3129831b`, `plugins/bob-ledger-tools/src/249q-plugin-ref-note-card-model.js` and `249r-plugin-ref-note-card-dom.js` | The model reads `frontmatter.agent` locally. Only the source byline is a link today. Supplying an href without changing that DOM branch still produces a span. `249s` handles both views. |
| `chezmoi` at `27fe06bf`, `home/dot_config/sase/sase.yml` and `home/bin/executable_bob_research_capture` | The configured command is a wrapper with a 300-second timeout. It checks the canonical path, strips a hash suffix, follows `later` from `bob ref show -f json`, and selects a reading. The hook template alone does not assemble the Bob command. |
| `sase-research-artifacts` at `20eb887`, `src/sase_research_artifacts/provider.py` | The Highlights hook accepts research-sidecar ADDs from commit, SDD and finalizer, filtering drafts, intermediate files and assets. Registration itself is a different producer. Renames can look like ADDs by the mover. Keep these filters. |
| `sase` at `ac868ebc8c`, `src/sase/file_hooks/{commit,models,dispatch,runner,context}.py` | The event and pending run already contain `agent_name`. The detached runner logs it but explicitly exports only the project from these fields. The project is a display name. An inherited agent variable, sidecar working directory or parent route is insufficient evidence. |

**Scale check.** A read-only `bob query` grouped `FROM "ref/chat"` by the presence of `agent`, `agent_url` and `source_url`. Of 898 rows, 26 had an agent name and 872 did not. None had either URL. Across 1,597 rows under `ref`, none had a truthy `report_agent`, `report_agent_url` or `report_artifact`. Those counts measure field presence. They cannot establish how many reports SASE actually published. A migration built on the old name would miss about 97% of the chat folder before even considering ambiguous names.

**Wrapper check.** I ran the unmodified wrapper against a temporary canonical fixture with lookup and subprocess calls mocked. With an unrelated ambient agent and candidate hook variables set, the three paths still passed only the target, `--include-id -N <stem> -P <project>` and force mode. A missing row selected `-f`, a ready, synchronized row with both counts at zero selected `-f=overwrite`, and an annotated row selected `-f`. Both argv construction sites must change. Factor them into one. Preserve the existing eligibility test, including its distinction between null and zero.

## Keep three identities straight

| What it answers | Solo report | Ordinary swarm | Swarm with a linker |
|---|---|---|---|
| Which agent should I revisit? | Verified producing agent | Verified lead `.final` | Same lead `.final` |
| Who added the canonical Markdown? | Producer | Lead | `.linker` |
| Which exact file did I read? | Producer’s registered file | Lead’s registered plain report | Linker’s registered plain report |

The last column is the critical integration test. In `sase-bob` at `e46f9dd`, `src/bob_sase/fanout.py::decide` binds only the research lead. The SASE research provider’s `xprompts/research_swarm.md` sends image, diagram and audio runs through a linker. The lead writes `<name>__final.md` in that case. The linker adds and registers `<name>.md`. The lead’s intermediate file is useful evidence for the relationship, but cannot identify the rendered edition.

**Compatibility finding for phase 8.** The umbrella plan requires one canonical report through the existing Highlights flow, immutable identity and no complete result without registration. The default swarm lead’s registration step is conditional on `run_linker or plan`. The provider test `test_research_swarm_defaults_to_three_expanded_agents` even asserts that the default final prompt lacks the registration command. I appended an integration note on `sase-1yx` with both cases. Make registration unconditional for the canonical publisher on delegated runs. I would simplify the general swarm template too, making registration explicit in the plain default branch, updating that test, and keeping the linker’s separate publication. That broader change creates a permanent snapshot for plain swarms and is a policy choice. A delegated-only branch is sufficient for the epic.

The Bob agent note under `agents/<year>/` tracks a delegation and may advance to a later run. The generated SASE agents-sidecar page is the external destination requested here. The typed `file:explicit:…` reference identifies the edition. A hosted page, a mutable `research:…` path, a task link, and a total artifact count are each insufficient as delivery evidence. Keep task binding, returns, review and acceptance under `sase-bob`. This feature creates no second binding or task writer.

## Proposed contract

The thin version is one verified name and URL pair, one hook invocation, one marker and two renderings. Treat edition verification as a separate requirement for delegated research. A person printing an ordinary report should never have to look up an artifact ID.

### Let SASE resolve the person and page

1. **Capture the producer at the source.** Extend the existing batch run with optional immutable context for matched events. Include the owning project key, producer run locator and owner-qualified agent, plus the commit and relative path already known to dispatch. At execution, provide those facts to the configured adapter through one versioned JSON environment value, for example `SASE_FILE_HOOK_CONTEXT_V1`. Unset inherited values first, preserve the existing `SASE_FILE_HOOK_PROJECT` and single path argument, and let old batches omit context. Keep context limited to identifiers. Never export the agent’s whole metadata, prompt or checkout secrets.
2. **Keep the existing retry key.** `dispatch.py::_batch_id` hashes `asdict(event)`, commit and hook names. Add enrichment to the run payload after computing the stable key, or explicitly preserve the former identity inputs. Otherwise reconciliation can dispatch the same ADD twice when a later attempt knows more. Recheck local trust as today. Keep extra lookups off unrelated hooks.
3. **Resolve only after filtering.** Let the wrapper call a small read-only `sase bob` adapter with the captured context, using structured JSON, argv and a short timeout. Keep SASE imports inside `bob_sase/sase_api.py`. Reuse the existing fan-out rule and the dispatch’s recorded lead when present. Verify the publisher belongs to this run, the lead belongs to this project and swarm, and the canonical report is their output. A text suffix replacement, an ADD from a mover, or the latest agent with that name does not meet this test. Standalone reports can use a directly attested producer. If the association is ambiguous, omit the credit.
4. **Ask the existing resolver.** In the owning project’s context use `hosted_link_resolver(store, project=key, primary_root=…).agent_url(name)` with the registry snapshot as appropriate. See `sase/src/sase/sdd/hosted_links.py:182–271,474–503`, `_git_remote.py::github_blob_url` and `tests/sdd/test_hosted_links.py`. SASE knows foreign owners, session members, legacy paths, configured remotes, encoded branches and the no-destination case. A session can go to `sessions/<global>.md` while a solo page goes to `agents/<global>/README.md`. A clan container has no page. Guessing `main`, a GitHub organization or a host from `-P` will eventually misroute someone.
5. **Use the registered edition.** Within the publishing run look up the explicit Markdown record for the canonical source, label and project. Compare its stored SHA-256 with the raw bytes Bob will freeze. Select exactly one matching identity. SASE’s `core/artifact_file_explicit.py` records these fields and exposes `list_explicit_artifact_files`. The output variable in `artifact_cli/create.py` is best effort. A missing variable alone is inconclusive. If publication transforms the source after registration, prefer registering the final bytes or supplying the exact registered Markdown with its original resource base. Never silently declare a differently hashed file equivalent.

This keeps SASE-specific selection out of the Rust renderer. If phase 8 already provides that verified result by implementation time, reuse it directly in the wrapper and drop the separate adapter lookup. One mapping should serve capture and the delegation collector.

**A resolved URL may still be publishing.** SASE’s `docs/reference/agents/hood-sync.md` describes a background outbox and an inline fallback. Use the authoritative branch URL once available. A live network probe at capture time could reject a private or pending page. Neither Bob nor the plugin polls. An absent destination on an otherwise valid report leaves the normal capture usable with one terse hook diagnostic. A known digest mismatch or contradictory run identity stops that attributed capture before any write and names the retry reason. A missing registration on a delegated request stays incomplete even if the report can be read.

### Give Bob explicit values

I would offer this small, paired argument for manual use and the hook. Both switches below are **proposed**. The second carries the optional edition evidence.

```sh
bob ref create report.md -P demo --include-id \
  --agent-page research.7.final "$resolved_https_url" \
  --report-artifact "$file_ref" "$sha256"
```

- `-G, --agent-page <NAME> <URL>` takes both values together. The caller supplies the display name and resolved URL. No silent lookup or global fallback. `-R, --report-artifact <REF> <SHA256>` requires a canonical explicit file ref and a 64-hex digest, checked against the frozen input in both Markdown creation paths. It works independently, so a missing page need not lose the file identity. Both use exactly two operands, appear alphabetically, and leave `-a` and `-A` untouched. For the automated path the wrapper supplies everything. A manual assertion is never evidence for closing a delegation.
- Limit the first release to external Markdown reports filed as `chat`, including queued intake, rereads and replacement. Reject an explicit incompatible route, missing operand or invalid pair with usage error before rendering. No inference from arbitrary Markdown frontmatter, an inherited SASE process, downloaded PDFs or a web article. Keep existing audio binding. An audio-only attach cannot add or replace provenance.
- Validate single-line bounded plain names, rejecting controls, bidi overrides and markup. Parse the URL strictly as credential-free HTTPS on an approved sidecar host with a normal blob path. Start with github.com and explicitly configured enterprise hosts. Reject queries, fragments, raw TeX metacharacters and malformed escapes. Preserve valid percent encoding. Render text and href using separate encoders. In Obsidian validate again before assigning the href, use text nodes, `noopener noreferrer` and no shell. Invalid metadata never becomes a clickable control.
- Give `-d` a short credit and edition preview, including any removal on overwrite. Add optional structured provenance where JSON is emitted. For `bob ref show/list -f json` expose a nullable `report` object with `agent`, `agent_url`, `artifact` on `RefRow`. Preserve schema 1 and the fields the wrapper reads. The current non-book overwrite preview in `overwrite/local.rs` takes a different output path. Test it directly. Do not make the hook parse a dry run.

### Persist it once per edition

Use a single validated `ReportProvenance` value for both the title credit and marker extras. The matching note properties should look like this synthetic example.

```yaml
report_agent: "research.7.final"
report_agent_url: "https://github.com/example/demo--agents/blob/main/agents/alice.atlas.research.7.final/README.md"
report_artifact: "file:explicit:0123456789abcdef01234567"
```

The name and URL travel together or are absent together. Where both modern and legacy credits exist, show only the modern credit and preserve the old field verbatim. Omit a missing artifact. Keep digest verification at ingest and use the preserved source digest for later verification. Keep the publisher and run proof in SASE. Do not put personal paths, prompts or task text in exported metadata. An agent name and sidecar URL themselves disclose project and owner information to anyone who receives the PDF. Limit automatic attribution to the intended library flow and show this in the preview.

**Use the page-one marker as the carrier.** It travels with a queued PDF even if the original checkout disappears. Bob already reads the first standalone `/Text` annotation and creates frontmatter through the sync projection. A visible `/Link` is a separate annotation. A lone marker URL would force readers to hunt in annotation text. A note-only follow-up edit would race filing, queue drain and sync.

Implementation details worth specifying before coding, under `src/native/highlights_ref/` unless noted.

- Thread the typed value through `create.rs` options and plan. Share marker extras between `plan_markdown`, `compose_markdown_marker`, `stamp_marker_for_outcome` and the **separate** `overwrite_markdown → stamp_overwrite_source` path. Paired return links cause a fresh composition. Overwrite starts with an empty plan marker, builds extras independently, and carries selected old user fields. Do not add these keys to that carry list. Extend staged metadata verification in `overwrite/{local,execute}.rs` to compare the whole expected tuple before install.
- Declare the flat keys as recognized marker fields with deterministic order and string round trips in `mod.rs`, `stamp.rs`, `marker.rs` and `model.rs`. Merely adding them to command-managed fields would reject them in a marker. Merely adding them to ordinary fields would let a note edit change marker data while the printed hyperlink stayed fixed. Treat them as **edition-owned**. On normal sync pin the tuple to the validated marker/base before resolving other fields in `projection.rs`. Report and restore note-only drift, including deletion. If the marker diverges from the stored edition or the expected page-one link is missing, report a conflict and never retarget the PDF in a scan. Keep existing stale-save recovery and unrelated edits intact. Classify the keys as importer-derived in `src/native/props/roles.rs` and Managed in the plugin.
- On overwrite replace the tuple as a unit. A deliberate uncredited replacement clears old generated values. A temporary resolver outage in the wrapper should hold a previously attributed overwrite for retry, so that a dependency outage cannot quietly erase a good credit. On reread the previous reading keeps its credit. Preserve archived copies. Renames and reparenting change neither agent nor edition. Retain the normal ingest locks, source store, marker-write coordination and recovery guarantees.
- Prevent replay before the wrapper chooses force mode. The same verified edition already filed or queued with the same credit is a replay, even if the reader has since annotated it. Use the immutable ref plus validated digest in the existing preflight and locked recheck. A replay after rename must find the original reading by artifact, independent of stem. Another edition can follow the existing overwrite/reread policy. If only an old stem matches across projects, refuse an ambiguous replacement. Do not open a second capture path from registration or the collector.
- For delegated completion, the collector should join the registered artifact to a filed row with that identity and its reading task using Bob’s JSON, allowing for a renamed or reparented note. A queued PDF is pending. A registration proves an edition exists, while a row proves filing. Check the SASE record independently of note text. Leave review and any closure decision to the epic’s existing rules.

## PDF feasibility test

I rendered a synthetic two-page report with Pandoc 3.1.11.1 and XeTeX from TeX Live 2026. I used Bob’s Markdown reader, title metadata, code-break Lua filter, return-link TeX, DejaVu faces, 10 pt size, 1.08 spacing, 0.85-inch margins, numbered headings and TOC. I compared the first-page raster and used `pdfinfo -url`, `mutool show` and `pdftotext -bbox` to inspect destinations and geometry.

| Variant | Measured result |
|---|---|
| Control with a matching body URL | One URI on page 2 |
| [Pandoc’s before-body include](https://pandoc.org/MANUAL.html#option--include-before-body) | Added a page-one URI, but the credit’s text began 66.1 pt below the bottom of the title. Visually it belonged to Contents. |
| Append a small centered line inside the title block | 18.7 pt gap. One page-one `/Link` with an [Adobe URI action](https://opensource.adobe.com/dc-acrobat-sdk-docs/library/pdfmark/pdfmark_Actions.html) and a 113.2 × 9.9 pt hit box. Same body URI still on page 2. Title metadata unchanged. |
| Unbounded long name | The box ended at x=716.9 on a 612 pt page. A middle-shortened label ended at x=366.9. |
| Encoded branch, underscore and synthetic fragment | Escaped values preserved the exact URI including `%2F`. A raw `#` inside the title macro broke TeX. Escaping fixed it. SASE’s current page resolver needs no fragment. |

Use `create.rs::render_temp_pdf_from` to pass a Bob-owned title extension through the existing LaTeX header. My prototype appended a paragraph to `\@title` at `\AtBeginDocument`, with a small sans `\href` and a single bounded box. It preserved the file’s input hash. Keep dynamic strings out of raw TeX until validated and encoded. Preserve any existing author and subtitle. The line cost about 29 pt before Contents in this fixture, so recalculate page anchors during the normal render. Test very long titles and require the credit on page one before publishing.

Leave the source Markdown and authored link numbering alone. `link_gate.rs` accepts HTTPS. Check the actual page-one action **after** that gate and after stamping, independently of the marker text. Normal `code_catalog.rs::build` uses named anchors. In contrast, verified attachment and recatalog can use `pdf_links.rs`’s first matching URI. Exclude the generated credit occurrence from that fallback so an identical body URL still maps to page 2. Test that the credit survives a real Highlights save and a later coordinated marker update.

The experiment stopped before Bob ingest. I did not exercise the actual desktop clients, remote authorization, live publication or a production-vault write. No historical PDF was changed.

## Tradeoffs and scope adjustments

- **Keep the hook, change the argument.** A bare name is appealing at the keyboard but forces Bob to discover the correct project, owner, session and remote. A supplied pair works offline and is replayable. The added cost sits in the SASE adapter, where that evidence exists.
- **Credit the lead, preserve the edition.** The publisher’s page alone would be cheaper. It answers the wrong question for illustrated or narrated reports. If publication history becomes a frequent need, add a publisher detail under Managed later.
- **Use a byline, skip a new card.** The existing Agent Card answers how a delegated task is going. A finished report needs one route back to context. The reading task, local Agent Card and external link keep distinct actions.
- **Apply prospectively.** No bulk inference or rewriting old annotated files. A future opt-in repair could offer a preview for exact historical matches and require an explicit rerender to promise a PDF change. An HTTPS link can go stale if a repository or branch moves. The visible name and immutable record give an independent route to recovery.
- **Keep the first delivery narrow.** No new Mac panel, backlink service, custom protocol, background polling, upload or public mirror. A richer inspector can consume the additive JSON later. Ordinary reports can ship with linked credit first. Enable the latter only with registration and replay checks.

These choices follow Bob’s `decisions:references-are-ingested-at-birth`, `decisions:reference-sources-are-preserved-write-once`, `decisions:code-copy-reads-render-time-catalog`, `decisions:open-pdf-writes-are-coordinated`, `decisions:reference-parent-is-projected-eagerly`, `decisions:reference-renames-keep-identity` as amended by `decisions:reference-ids-follow-file-stems`, and `decisions:card-editors-cover-authored-type-specific-fields`.

## Release checks

1. Land the optional Bob contract and plugin reader first. Exercise real Markdown creation, `-d`, a paired return link, a Listen card, queued `-k` then drain without the original report, scan twice, rename and reparent. Assert identical destinations, stable task identity, exact source bytes, correct code and body-link pages, and no second scan write.
2. Exercise the adapter and wrapper with solo, lead, linker, unregistered, moved, ambiguous, foreign-owner, session, missing remote, delayed publication, forged environment and stale batch fixtures. Include the default no-plan swarm. Retry the same event before and after annotations. Require one edition, one reading task and one bind. Verify an unsafe URL, changed input or failed render cannot partially install a linked edition.
3. Test replacement by a different lead, reread after annotation and interrupted overwrite recovery. Inspect the live and archived metadata independently. Roll out the wrapper last, once every producing host accepts the arguments. Roll back by disabling forwarding, keeping readers and stored data. Never retry an arbitrary failed create with the flags removed.
4. On the Mac, open a linked fixture from each Obsidian view and from Highlights, then annotate, save, scan and click again. Compare the resolved page with SASE’s own agent link. Check narrow, folded, dark and plugin-off notes, an old name-only note and a non-agent article. Verify private fixtures disclose no prompt or vault text to public outputs.

## Recommended solution

**Ship one linked SASE byline on the Ref Card and under the PDF title.** Resolve the accountable agent in SASE, carry its name and canonical HTTPS URL through the existing capture wrapper, and let Bob render both from the same validated values. Keep the published edition’s immutable file identity alongside them. The acceptance test I would prioritize is an audio-enabled delegated swarm whose linker publishes the report, whose PDF waits in intake, and whose lead is still one click away after the reference is renamed.
