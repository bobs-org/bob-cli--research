# Link research refs to the SASE agent sidecar page

Researcher: `grk`. Independent swarm report. Do not treat this as the synthesis.

- **Question:** How should vault task `^link-ref-note-to-agent` (“Ref notes should link to the sase agent's sidecar page!”) be implemented so the feature is intuitive, reliable, and beautiful? Critique the first-thought plan, adjust requirements where justified, and recommend a solution.
- **Evidence:** vault task `~/bob/bob.md` `^link-ref-note-to-agent` (WIP, created 2026-12-17) plus child req “The ref PDF should also contain a link somewhere to this agent sidecar page!”; glossary Reference Note, Ref Card, Ref Panel, Reference Task, Capture, Property Card, Command Chip, Copy Chip; `decisions:reference-renames-keep-identity`, `decisions:reference-ids-follow-file-stems`, `decisions:reference-sources-are-preserved-write-once`, `decisions:references-are-ingested-at-birth`, `decisions:open-pdf-writes-are-coordinated`, `decisions:reference-parent-is-projected-eagerly`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:snapshots-top-the-cabinet-stack`, `decisions:code-copy-reads-render-time-catalog`, `decisions:mac-capture-is-a-thin-client`, `decisions:bob-cli-releases-ride-a-daily-train`; `cli_rules.md`, `docs.md`, `sase_artifacts.md`; bob-cli `src/native/highlights_ref/{create,stamp,mod,model,frontmatter}.rs`, `docs/reference/plugins/ref-card.md`, `docs/highlights-ref-sync.md`, `docs/highlights-create.md`, `docs/agents.md`, `src/native/agent_signature.rs`, `src/native/ref_library/mod.rs`; SASE `src/sase/file_hooks/{runner,commit}.py`, `src/sase/sdd/hosted_links.py` `HostedLinkResolver.agent_url`, `src/sase/_git_remote.py` `github_blob_url`, `src/sase/sase_agent.py` `sase_agent_page_path`, `src/sase/ace/tui/models/agent_page_url.py` `agent_publishes_page`, `docs/reference/config/prompts-and-tools.md`, `docs/reference/agents/hood-sync.md`, `docs/reference/artifact-links.md`; chezmoi `home/bin/executable_bob_research_capture`; live `sase file-hook list -j` hook `research-highlights`; vault census of `ref/` `agent:` keys; prior research `research:202612/ref_pdf_local_links/ref_pdf_local_links.md`.
- **Date of evidence:** 2026-12-17 (bob-cli `350b046b`, SASE `ac868ebc8c`, chezmoi `27fe06bf`).
- **Figures:** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config, DejaVu Sans.

| Figure | Size | Fit |
| --- | --- | --- |
| Who supplies the SASE agent name? | 490.281 × 950.672 px | 93.9% |
| When is the PDF agent link clickable? | 593.574 × 650 px | 100.0% |

## Bottom line

**Build it. Keep the first thought's shape — an explicit producer flag on `bob ref create`, driven by the SASE research-highlights hook — and repair three details that would make the feature clumsy, unreliable, or ugly.**

1. **Do not take `-a`.** On `bob ref create`, `-a` is already `--audio`. The long option is `--agent`. Pair it with unused `-E` (the author flag is already `-A`). Add optional `-u/--agent-url` for the hosted sidecar page.
2. **The hook discovers the producer.** Agents do not call `bob ref create`. `bob_research_capture` already owns create. The file-hook run dict already has `agent_name` and logs it; the child environment currently exports only `SASE_FILE_HOOK_PROJECT`. Export `SASE_FILE_HOOK_AGENT` and `SASE_FILE_HOOK_AGENT_URL` the same way, then pass `--agent` / `--agent-url`.
3. **Reuse frontmatter `agent:`. Add `agent_url:` for the click.** Twenty-seven live library notes already store SASE names in `agent:`, and the Ref Card already paints **agent report** when that key is present. Modern hook captures dropped the field because source Markdown no longer carries it and create never stamps it. The missing piece is a **scheme-full https URL** on the note, the card, and the PDF.

The child requirement is right: the PDF needs a real click, somewhere obvious. Relative `/URI`s are dead (`research:202612/ref_pdf_local_links`). The click is an absolute GitHub blob URL of the agents-sidecar page, the same formula `HostedLinkResolver.agent_url` already uses. A name without an https URL still stamps provenance and prints as text.

This is reverse provenance from the library to the SASE hood. It is compatible with epic `sase-1yx` (Bob → SASE dispatch) as long as it never binds vault `bob agents` notes, never writes `#agent` onto the reading task, and never launches anything.

![The SASE commit run already knows the producer. The file hook exports that name and a hosted URL. bob ref create stamps YAML, and the Ref Card and PDF become the reading surfaces.](producer_flow.png)

**Caption.** The file hook already has `agent_name`. Export it, stamp it, and paint it. Agents do not remember a create flag.

## The vault task, read precisely

`bob.md` WIP, created 2026-12-17 07:46, `^link-ref-note-to-agent`:

> Ref notes should link to the sase agent's sidecar page!
>
> - [ ] The ref PDF should also contain a link somewhere to this agent sidecar page!
>
> **Notes**
> - I was thinking that we could implement this by adding a new `-a|--agent` option to the `bob ref create` command that takes a sase agent's name as an argument, for example.
> - We would then update the sase hook that runs the `bob ref create` command to use that option.
> - That is just my first thought though. Think hard about the best way to implement this.
> - *2026-12-17 09:03* — Make sure that this functionality plays nice with the sase-1yx epic bead (leave notes on that bead if necessary/desirable).

Two product claims, plus a sketch of the CLI, plus an epic-hygiene note:

| Claim | Verdict |
| --- | --- |
| The reference note links to the SASE agent's sidecar page | Keep. The Obsidian surface is the Ref Card byline (name → https sidecar URL). YAML holds identity. |
| The PDF contains a clickable link to that page | Keep. Put it in the masthead as an **Agent · name ↗** chip, the same family as a recorded `source_url`. |
| Add `-a|--agent` on `bob ref create` and teach the hook | Keep `--agent`. Change the short flag. The hook passes it; agents do not. |
| Play nice with `sase-1yx` | Keep. This feature is library → sidecar provenance. Dispatch, `#agent` admission, and vault agent notes stay on that epic. |

## Is this a good idea?

**Yes.** The pain is real, small, and at birth.

Research reports enter the library through `research-highlights` → `bob_research_capture` → `bob ref create`. Older captures still carry `agent: research.5.final` (and `highlights_marker_fields: [agent]`). A 2026-12-17 vault census found **27** `ref/` notes with `agent:`, 20 of them `research.*` names. **673** chat refs with `source_markdown:` have **zero** `agent:` keys — including the modern hook capture `ref/chat/url_capture_ref_parent_requirement.md`. The Ref Card already knows how to say “agent report” when the key is present; modern reports never get the key, so the byline stays mute, and the PDF has nowhere to point.

The SASE hood already publishes a page per agent (`docs/reference/agents/hood-sync.md`: `agents/<global-name>/README.md` or `sessions/<global-session>.md`). `HostedLinkResolver.agent_url` already turns a name into `https://{host}/{owner}/{repo}/blob/{branch}/{path}`. The TUI Agents tab already shows those URLs. The library is the one surface that still cannot walk back to the producer.

The first-thought CLI is the right *kind* of seam: create is the birth of the reference (`decisions:references-are-ingested-at-birth`). Stamping producer there keeps identity, parent, and provenance in one write. The repairs below are about who fills the flag, which short letter to use, and how the click is stored.

### Three different `agent` words

This feature is easy to aim at the wrong species.

| Species | Home | Example | This task |
| --- | --- | --- | --- |
| Vault agent note | `~/bob/agents/<YYYY>/<stem>.md`, `bob agents -a/--agent` | `sase-1yx.land` | Out of scope. `docs/agents.md`: `agents:` config is unrelated to record `agent:`. |
| Record signature | Record-note `agent:`, host-qualified from `agent.name_env` | `apollo.research.91.grk` | Out of scope. `src/native/agent_signature.rs`. |
| Ref producer | Reference-note `agent:`, SASE agent name | `research.5.final` | **This task.** Sidecar page via `HostedLinkResolver.agent_url`. |

`bob ref list --origin agent-report` is a fourth, coarser fact: every `ref/chat/` note is `origin: "agent-report"` from path / `ref_type` (`ref_library/mod.rs`). That filter does not name a producer. Do not treat it as this feature.

## Requirement adjustments (explicit)

1. **Long option `--agent`; short `-E`.** `cli_rules.md` requires a short alias. Create already uses `-a/--audio` (`create.rs` 739–747) and `-A/--author`. `-E/--agent` sits next to author in help. Do not hard-rename `--audio`.
2. **Optional `-u/--agent-url URL`.** bob-cli does not call `sase` and does not know agents-sidecar remotes. The hook (or a careful human) supplies the hosted blob URL. bob stores it and paints it. A name without a URL is still valid provenance.
3. **Reuse `agent:`. Add `agent_url:`.** Do not invent `sase_agent:`, `produced_by:`, or a wikilink to `agents/`. Live notes and the Ref Card already speak `agent:`. `agent_url:` is the clickable sibling, parallel to `source_url:` for articles.
4. **Promote both to standard synced extras.** Today `agent` is an unknown extra that only round-trips when listed in `highlights_marker_fields`. `MARKER_EXTRA_ORDER` is `source_url`, `source_note`, `author`, `published`, `summary`, `captured`, `return_links`, `hidden_notes` — no `agent`. Add `agent` and `agent_url` to `COMMON_USER_FIELDS` and `MARKER_EXTRA_ORDER` so new captures do not need the opt-in list.
5. **The hook exports the producer; create stays the writer.** SASE `runner.py` copies the process environment, pops only `SASE_FILE_HOOK_PROJECT`, and sets it from the run. Inherited `SASE_AGENT_NAME` from a host worker can be the wrong agent. Add `SASE_FILE_HOOK_AGENT` (and `SASE_FILE_HOOK_AGENT_URL`) with the same pop-then-set pattern. `bob_research_capture` reads them and appends flags. Missing agent: still capture (hooks are non-gating); omit the flags.
6. **PDF chip is a masthead hyperlink, not a footnote and not a command chip.** `^ref-pdf-chips` is a separate blocked task. Inject at render from stored `agent` / `agent_url` (pandoc metadata + Lua/TeX, the listen-card pattern in `create.rs` tests). Do not mutate the write-once source store (`decisions:reference-sources-are-preserved-write-once`).
7. **Clickable means `https://` (or `http://`).** Scheme-less paths are dead (`research:202612/ref_pdf_local_links`). Unsafe or non-HTTP URLs are omitted, matching the Ref Card's `source_url` rule. A name-only stamp prints as text.
8. **Ref Card byline shows the agent *name* as the link.** Today's generic “agent report” label is the hook. The beautiful version is `research.9n.final ↗` (or `Agent · research.9n.final`) pointing at `agent_url`. Painting reads YAML; the plugin does not spawn bob (`decisions:cabinets-absorb-catalogs-at-render-time`).
9. **Do not inject a body paragraph or a managed task-line link.** The reading task stays `#task #ref`. Cabinets keep stored catalogs byte-for-byte. YAML + card + PDF are the three surfaces.
10. **Do not PDF-capture swarm drafts.** Live hook `agent_name_globs` already vetoes `research.*.{cdx,cld,grk,mus,gem}`. The lead's canonical `<YYYYMM>/<stem>.md` (or `<name>/<name>.md`) links to the **lead** agent. This report itself is a draft; the synthesis is the library object.
11. **Producer is provenance, not identity.** `id` still follows the file stem (`decisions:reference-ids-follow-file-stems`). Rename keeps `agent` / `agent_url` like `source_url`.
12. **Overwrite updates the producer; a reread stamps the new producer on the new reading.** Unread `-f=overwrite` replaces YAML and the PDF chip. Annotated reread `__vN` is a new capture of a new producer.
13. **Validate names; refuse only the explicit flag.** Grammar: non-empty, ≤64 chars, `[A-Za-z0-9][A-Za-z0-9._@+-]*` with at least one letter — the same family as `is_valid_agent_name`, **without** host-qualifying. Historical `research.5.final` stays a legal value. Explicit `--agent` with a bad name exits 2. The hook omits a missing/blank env rather than failing the capture.
14. **Tolerate eventual 404.** `agent_publishes_page` is true only for Done agents with commits. The hook often runs while the member is still finalizing. Construct the formula URL anyway. Hood-sync publishes the page shortly after. A dead click that will resolve is better than omitting the chip; a *scheme-less* click is worse than text.
15. **Backfill is out of v1.** The 27 named notes already have `agent:`. Adding `agent_url:` later is a note-only scan (and a coordinated PDF write only if the marker must match). Do not rewrite the library in this change.
16. **Additive CLI/JSON. No `!` unless a field is removed.** `schema_version` stays 1. `bob ref list/show` grow optional `agent` and `agent_url`. Mac Capture uses `decodeIfPresent` (`decisions:mac-capture-is-a-thin-client`). No `Cargo.toml` / `CHANGELOG.md` edits (`decisions:bob-cli-releases-ride-a-daily-train`). `just docs-gen` for the new flags (`docs.md`).
17. **Do not write SASE `produced-by` links from bob.** That relation is a read-only projection from stitches (`docs/reference/artifact-links.md`). The vault field is the product contract.
18. **`sase-1yx` stays a dispatch epic.** Do not add `#agent` / `#agent_plan` / `#agent_research` to reading tasks. Do not call `bob agents bind`. Do not write `~/bob/agents/`. After this design is accepted, leave a short note on `sase-1yx` that the library now points at sidecar pages so a later `#agent_research` launch can close the loop. This checkout could not resolve bead `sase-1yx` in bob-cli or the SASE project beads store; the implementer should write that note when the bead is at hand.

## What exists today

Verified 2026-12-17 unless noted.

**Create has no producer flag.** `CreateOptions` carries author, published, parent, status, title, audio, listen — no agent. Markdown `compose_markdown_marker` stamps author, published, summary, source_note, captured, return_links, hidden_notes. Source YAML `agent:` is not copied.

**`-a` is audio.** `create.rs` `.long("audio").short('a')`. Force is `-f`. Unused shorts on create include `b, d, e, E, g, u, v, x, y, z` (and several capitals). `-E` and `-u` are free.

**The hook already knows the name and does not export it.** `commit.py` `attributed_agent = agent_name if agent_name is not None else current_agent_name()`. `runner.py` logs `agent: {run.get('agent_name') or '-'}`. Child env: pop `SASE_FILE_HOOK_PROJECT`, set from `_exported_hook_project`. Docs (`prompts-and-tools.md`) describe only that variable. Live user hook: `command: bob_research_capture`, timeout 300s, sidecar `research`, producers `commit|sdd|finalizer`, ops `ADD`, path globs admit `20*/*.md` and `20*/*/*.md`, veto `__*.md` drafts and companion assets, `agent_name_globs` veto swarm researcher names.

**`bob_research_capture` always calls create the same way:** `bob ref create TARGET --include-id -N name -P $SASE_FILE_HOOK_PROJECT [-f|-f=overwrite]`. First-capture / overwrite / reread are already solved. The argv has no producer.

**Ref Card already paints the label.** `docs/reference/plugins/ref-card.md`: byline shows author, duration, host from `source_url`, published date, “and an `agent report` label when `agent:` is present.” Unsafe or non-HTTP source URLs are omitted. Properties groups identity/sync keys under Managed; `agent` is an ordinary citation field today.

**Marker extras already round-trip unknown keys** when listed in `highlights_marker_fields`. `new_user_onboarding_recommendations_consolidated.md` is the exhibit: `agent: research.5.final`, `highlights_marker_fields: [agent]`, marker base JSON includes `agent`. Standard user fields in `docs/highlights-ref-sync.md` do not include `agent`.

**Sidecar URLs are formulaic GitHub blob links.** `github_blob_url` → `https://{host}/{owner}/{repo}/blob/{branch}/{path}`. `sase_agent_page_path` picks member `agents/<global>/README.md`, session `sessions/<global>.md`, or a legacy family redirect. `agent_publishes_page` gates the TUI on Done + commits + named + not a clan container. Formula construction does not need the page to exist yet.

**PDF local-link research already set the click policy.** Every clickable PDF `/URI` needs a scheme. Unopenable targets print as text. An agent chip that used a vault-relative path would ship dead.

**Listen cards already inject a bound URI at render** via pandoc `--metadata bob-listen-uri=obsidian://…` and a Lua filter (`create.rs` `listen_filter_renders_card_and_encoded_play_link`). That is the visual and technical analog for an Agent chip with an https target.

**Vault agent notes are a different product.** `sase-1yx.land` lives at `agents/2026/sase-1yx.land.md` with `bob agents` frontmatter (`agent: sase-1yx.land`, `task: "[[sase#^bob]]"`). Linking a research PDF at that note would point at the *dispatch* land agent, not the researcher who wrote the report.

## Governing decisions

| Decision | What it forces here |
| --- | --- |
| `decisions:references-are-ingested-at-birth` | Stamp producer in the same create that files the PDF, note, and task. |
| `decisions:reference-sources-are-preserved-write-once` | Do not edit research sidecar Markdown to insert a link. Render-time metadata only. |
| `decisions:reference-ids-follow-file-stems` | `agent` is provenance. `id` stays the stem. |
| `decisions:reference-renames-keep-identity` | Rename keeps `agent` / `agent_url` with `source_url` and dates. |
| `decisions:open-pdf-writes-are-coordinated` | Marker extras that include `agent`/`agent_url` are written at create through the existing stamp path. v1 does not bulk-rewrite open library PDFs. |
| `decisions:code-copy-reads-render-time-catalog` | If the Agent chip is a real link in the PDF, `bob ref links` / the catalog should record that https target the same way other URI links are recorded. |
| `decisions:cabinets-absorb-catalogs-at-render-time` | No stored H2 for the agent. The card paints from YAML. |
| `decisions:snapshots-top-the-cabinet-stack` | Do not add a numbered cabinet for producer. Byline only. |
| `decisions:mac-capture-is-a-thin-client` | No capture-grammar work. Additive JSON fields only. |
| `decisions:bob-cli-releases-ride-a-daily-train` | Agents never edit versions or changelog. Additive flags. |
| `decisions:reference-parent-is-projected-eagerly` | `-P` / residence stay as they are. Producer is orthogonal to parent. |

No accepted decision currently says a research reference must (or must not) name its SASE producer. The Ref Card's “agent report” sentence is the closest contract, and it already assumes `agent:` exists.

## Alternatives considered

**A. Agents call `bob ref create --agent $SASE_AGENT_NAME`.** Rejected. Create is owned by the host hook. Swarm drafts are filtered out of Highlights on purpose. Asking every researcher to remember a flag would miss the lead synthesis, which is the object Bryan actually reads.

**B. Steal `-a` from `--audio`, or omit a short flag.** Rejected. Hard-renames are forbidden. Public longs need shorts.

**C. New YAML key (`sase_agent:`, `produced_by:`).** Rejected. 27 notes and the Ref Card already use `agent:`.

**D. Wikilink to `~/bob/agents/`.** Rejected. Those notes are Bob dispatch records (`bob agents bind`). The task asks for the SASE sidecar page.

**E. Name only; bob constructs the GitHub URL.** Rejected. Path layout is session vs member vs legacy family, owner-globalized, and remote-specific. That knowledge lives in SASE. bob storing a URL the hook already resolved keeps the dependency pointing the right way (SASE → bob).

**F. URL only; drop the name.** Rejected. URLs 404 until hood-sync, remotes move, and blob paths change. The name is the durable identity; the URL is the click.

**G. Mutate the research Markdown with a provenance heading.** Rejected. Write-once source store. Swarm reports would also pick up a body line they should not own. Render-time injection keeps the sidecar clean.

**H. Body paragraph on the ref note.** Weak. Source mode would show a bob-owned line that cabinets try not to invent; the PDF is rendered from the research source, so a ref-note body link would not appear in the PDF anyway. Card + PDF chip cover both readers.

**I. Command/copy chips in the PDF.** Out of scope (`^ref-pdf-chips`). A real `\href` chip is enough and ships now.

**J. SASE `produced-by` artifact links instead of vault YAML.** Wrong layer. Bryan reads Highlights and Obsidian, not the agents-sidecar link table. Projection is stitch-owned and read-only from the CLI.

**K. Inherit `SASE_AGENT_NAME` in the hook child.** Unsafe. `runner.py` already pops `SASE_FILE_HOOK_PROJECT` because inherited values lie. The same bug exists for agent names. A dedicated `SASE_FILE_HOOK_*` pair is the reliable copy.

## Recommended solution

Stamp the committing SASE agent at `bob ref create`, feed that stamp from the research-highlights hook, and paint one obvious click on the Ref Card and on page 1 of the PDF.

### CLI

```bash
bob ref create report.md -P sase --include-id -N topic \
  -E research.9n.final \
  -u 'https://github.com/bobs-org/bob-cli-agents/blob/main/sessions/research.9n.final.md'
```

Help (alphabetical with the rest of create):

- `-E, --agent <NAME>` — SASE agent that produced this source. Stamps `agent:` on the note and PDF marker.
- `-u, --agent-url <URL>` — Hosted sidecar page for that agent. Stamps `agent_url:`. Requires `--agent`. Must be `http://` or `https://`.

Manual use stays legal. The hook is how research captures get it every time.

### Hook

SASE file-hook runner, parallel to project:

1. Pop inherited `SASE_FILE_HOOK_AGENT` and `SASE_FILE_HOOK_AGENT_URL`.
2. Set `SASE_FILE_HOOK_AGENT` from `run["agent_name"]` when present.
3. Set `SASE_FILE_HOOK_AGENT_URL` from `HostedLinkResolver.agent_url(name)` when that returns a blob URL.

`bob_research_capture`: if `SASE_FILE_HOOK_AGENT` is non-blank, append `-E` and the name; if `SASE_FILE_HOOK_AGENT_URL` is non-blank, append `-u` and the URL. Keep first-capture / overwrite / reread logic unchanged. Blank agent: capture without producer (stderr warning is enough).

Update SASE docs next to the existing `SASE_FILE_HOOK_PROJECT` paragraph.

### Storage

```yaml
agent: research.9n.final
agent_url: https://github.com/bobs-org/bob-cli-agents/blob/main/sessions/research.9n.final.md
```

Both join `COMMON_USER_FIELDS` and `MARKER_EXTRA_ORDER` (after `source_url` is a readable place: what, then who). New notes do not need `highlights_marker_fields: [agent]`. Existing notes that already list `agent` there keep working.

`bob ref list/show -f json` grow optional string fields `agent` and `agent_url`. Human list can show a quiet producer column later; v1 JSON is enough.

### Ref Card (bob-plugins)

When `agent:` is present, the byline shows the **name**. When `agent_url:` is a safe HTTP(S) URL, the name is a hyperlink (external, same treatment as the `source_url` host). When the URL is missing, the name is plain text and the old “agent report” sense remains. No new cabinet. No bob spawn.

### PDF

At Markdown (and `-M` snapshot) render, if `agent_url` is http(s), emit an **Agent · {name} ↗** chip on page 1 — masthead row, not a buried last-page footnote. Bind it with `\href` / pandoc metadata, listen-card style. If only `agent` is set, print `Agent · {name}` as a Span with no `/URI`. Catalog the https target so `bob ref links` can copy it (`decisions:code-copy-reads-render-time-catalog`).

![A missing producer still captures the report. A name plus an https sidecar URL becomes a clickable chip. A name without a URL prints as text, never a dead click.](pdf_link_rule.png)

**Caption.** Hooks stay non-gating. Clicks stay scheme-full. The name always survives.

### Reliability

- Explicit `--agent` with a bad name: refuse (`agent_name_invalid` family, value not echoed if we ever log it).
- `--agent-url` without `--agent`: refuse.
- Non-HTTP `--agent-url`: refuse.
- Hook missing name: capture, no stamp.
- Hook has name, URL construction failed: stamp name, PDF prints text, Ref Card shows the name without a click.
- Page unpublished at T0: still stamp the formula URL; hood-sync heals the 404.
- Overwrite of an unread ready note: replace `agent` / `agent_url` with this run's producer.
- Reread: new `__vN` carries the new producer; earlier readings keep theirs.

### Beauty

Intuitive: the card says the agent's actual name, and clicking it opens the hood page Bryan already uses in the TUI. The PDF says the same thing in the same place titles and source URLs already live.

Reliable: one writer (create), one discoverer (hook), durable name, scheme-full URL, non-gating hook, no stolen flags, no vault-agent collision.

Beautiful: one chip, one byline, no extra H2, no body clutter, no command-chip placeholder, no dead blue text.

### Implementation order

1. **bob-cli** — flags, YAML, marker extras, PDF chip, JSON, docs-gen, tests. Usable by hand the same day.
2. **sase-org/sase** — `SASE_FILE_HOOK_AGENT` / `_URL` export, docs, tests that inherited values are popped.
3. **chezmoi `bob_research_capture`** — pass the flags.
4. **bob-plugins** — Ref Card byline hyperlink and name label.

(1) is the product. (2)+(3) make research captures automatic. (4) is the Obsidian half of “ref notes should link.” Landing (1) without (4) still gives YAML and a PDF click.

Mark the bob-cli commit `feat(ref)` (additive). SASE `feat(file-hooks)`. Chezmoi a hook script bump. Plugins `feat(ref-card)`.

### Tests worth writing

- Create with `-E` stamps `agent:` and marker extra; without `-u`, no `agent_url`, PDF has no `/URI` for the agent.
- Create with `-E` and `-u https://…` stamps both; PDF page 1 has that https `/URI`; `bob ref links` lists it.
- `-a` remains audio. `-E` does not bind `--audio`.
- `--agent-url` without `--agent` refuses. Bad name refuses. `javascript:` URL refuses.
- Overwrite replaces producer. Reread keeps the old reading's producer.
- Hook unit: missing `SASE_FILE_HOOK_AGENT` keeps today's argv; present name adds `-E`; present URL adds `-u`.
- SASE runner: inherited `SASE_FILE_HOOK_AGENT=wrong` is popped; attributed `agent_name` is exported.
- Ref Card: `agent:` without URL paints the name; with http(s) URL the name is a link; non-HTTP URL omitted.

### Play nice with `sase-1yx`

Epic 2–5 is Bob → SASE: `#agent` (later `#agent_plan`, `#agent_research`) as the one admission authority. This task is the opposite arrow: a finished research PDF pointing at the hood page of the agent that wrote it.

Safe overlap: when `#agent_research` later launches, the captured report will already name that agent.

Unsafe overlap, do not do:

- Binding the reading task to a vault agent note.
- Treating `agent:` on a ref as a `bob agents` stem.
- Adding `#agent` to `#task #ref`.
- Asking `sase-1yx` to wait on this flag.

When the bead is reachable, a one-paragraph note: *Library research refs will stamp `agent:` / `agent_url:` from the file hook. That is provenance into the agents sidecar, not a dispatch gate.*

## Risks

- **URL 404 at first click.** Expected until hood-sync. Keep the chip; the formula is stable. Teaching copy can say the page appears after agent sync.
- **Session vs member path.** `HostedLinkResolver.agent_url` already prefers the committing name and falls back to session/family files when present. The hook should call that function rather than guess `sessions/{name}.md`.
- **Lead vs swarm member.** Highlights captures the lead report. The lead's name is the right stamp. Draft `__grk.md` files stay out of the library.
- **Three `agent` words.** Docs and help must say “SASE agent name” and show `research.9n.final`, never `bob agents -a`.
- **Plugin lag.** YAML and PDF clicks work on bob-cli master the next train day; the byline hyperlink waits on a plugins sync. Acceptable: the note still *has* the URL.
- **Open PDF coordination.** v1 writes extras only at create/overwrite. A later note-only `agent_url` backfill must not sneak a Highlights write.

## Memory and docs after landing

- New decision strand once behavior ships: *Research references stamp their SASE producer at create; the name is `agent:`, the click is `agent_url:`, and the hook is the discoverer.*
- `docs/highlights-create.md` — flags, YAML, PDF chip.
- `docs/highlights-ref-sync.md` — `agent` / `agent_url` in the standard extras list.
- `docs/reference/plugins/ref-card.md` — byline name + link.
- SASE `prompts-and-tools.md` — the two new env vars.
- Glossary: one sentence on Reference Note that `agent:` names the SASE producer when present.

## Recommended solution (one paragraph)

Add `-E/--agent NAME` and `-u/--agent-url URL` to `bob ref create`; stamp `agent:` and `agent_url:` as standard marker extras; paint the name as the Ref Card byline link and as an **Agent · name ↗** PDF masthead chip when the URL is http(s), otherwise print the name as text. Have SASE export `SASE_FILE_HOOK_AGENT` and `SASE_FILE_HOOK_AGENT_URL` from the run dict / `HostedLinkResolver.agent_url`, and have `bob_research_capture` pass those flags. Keep `-a` as `--audio`, keep vault `bob agents` and record signatures untouched, keep swarm drafts out of Highlights, and treat `sase-1yx` as a separate dispatch epic. That is the intuitive, reliable, and beautiful version of Bryan's first thought.
