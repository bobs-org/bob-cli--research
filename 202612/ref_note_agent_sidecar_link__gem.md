# Linking Reference Notes and PDFs to SASE Agent Sidecar Pages

> **Task:** `^link-ref-note-to-agent` (`~/bob/bob.md`) — Ref notes and their rendered Highlights PDFs should link to the producing SASE agent's hosted GitHub sidecar page, playing cleanly with the `sase-1yx` epic.

## Executive Summary & Verdict

**Verdict: Strong yes — build this feature, but invert where the URL is resolved and fix four sharp traps in the initial sketch.**

Linking a reference note and its reading PDF directly back to the SASE agent's hosted sidecar page closes an obvious provenance loop: while reading a research report in Highlights on macOS/iPad or reviewing its Ref Note in Obsidian or Bob Refs, one click opens the exact run record (prompt, commits, sibling swarm researchers, artifacts, and chat transcript). Almost every building block already exists:

- SASE already resolves hosted agent sidecar URLs **locally with zero network calls** (`sase/agents_sync/links.py:20`, `sase/sdd/hosted_links.py:182`) and already captures `agent_name` inside `file_hooks`.
- `bob-cli` already carries PDF marker extra fields (`MARKER_EXTRA_ORDER`), `COMMON_USER_FIELDS`, write-once `source.md` preservation, `bob-listen-uri` pandoc metadata injection, and TikZ pill macros (`return_links.tex`).
- Obsidian's **Ref Card** *already reads* `frontmatter.agent` and renders a plain-text byline item (`249q-plugin-ref-note-card-model.js:272-278`) — it only lacks a URL to make it clickable.

However, Bryan's initial sketch — adding `-a|--agent <sase-agent-name>` to `bob ref create` and having the hook pass the agent name — should be **refined** along six justified requirement adjustments:

| # | Initial Sketch | Recommended Adjustment | Why It Is Justified |
|---|---|---|---|
| **1** | `bob ref create -a <sase-agent-name>` resolves or implies the SASE URL inside `bob-cli` | **Invert resolution:** SASE resolves the hosted URL at file-hook time and exports `SASE_FILE_HOOK_AGENT` + `SASE_FILE_HOOK_AGENT_URL`; `bob ref create` accepts generic, SASE-agnostic `--agent <NAME>` and `--agent-url <URL>` | Preserves the hard boundary *"bob knows nothing about SASE"* (`sase-bob/README.md:29`). Computing a sidecar URL requires the project's `agents` sidecar remote (which varies by org/host: `bobs-org/bob-cli--agents`, `sase-org/sase--agents`, `bbugyi200/body--agents`), default branch, owner identity (`bbugyi200.athena` vs `bbugyi200.apollo`), and solo-vs-session path (`agents/` vs `sessions/`). `bob-cli` cannot compute this without duplicating SASE or shelling back out to `sase`. |
| **2** | Short flag `-a\|--agent` | **Long-only `--agent` and `--agent-url`** (no short flags) | `-a` is already taken by `-a, --audio <PATH>` and `-A` is already taken by `-A, --author <NAME>` on `bob ref create` (`src/native/highlights_ref/create.rs:723-746`). |
| **3** | Implicitly link whichever agent triggered the file hook | **Link `.final` (the swarm lead) on linked research swarms**, falling back softly to `.linker` if `.final` URL lookup fails | Under Bryan's default `rsa` snippet (`image=true`), `.final` commits `<stem>__final.md` (ignored by `!20*/*/*__*.md`) and **`.linker`** commits `<stem>.md`, firing `research-highlights`. Attributing to `.final` links the actual synthesis chat/prompt, matches all 26 historical swarm refs in `~/bob/ref/chat/`, aligns 1:1 with `#bob` (`sase-bob/src/bob_sase/fanout.py:21`) and `sase-1yx.8` (`#agent_research` binds the swarm lead only), and avoids the background publication race because `.final` is already published before `.linker` finishes. |
| **4** | Frontmatter field + PDF link (unspecified field/surface scope) | **Dedicated `agent` + `agent_url` pair** (never overload `source_url`), classified as `Role::Derived`, folded into Ref Card's **Managed** properties drawer, and exposed additively on `RefRow` JSON + **Mac Bob Refs** | `source_url` is the URL deduplication key and re-clip target (`sources.rs`, `decisions:reference-ids-follow-file-stems`), and a ref can carry *both* `source_url` and `agent` (already observed in `~/bob/ref/blogs/netclode.md`). Folding `agent`/`agent_url` into Ref Card Managed properties keeps the `-0` cabinet tidy; additive `RefRow` fields unlock Mac Bob Refs for free. |
| **5** | PDF link placed "somewhere" | **Page-1 title-block provenance pill** (between `\maketitle` and `Contents`) via pandoc metadata + existing TikZ/LaTeX palette, registered in `code_catalog.lua` — **zero edits to `source.md`** | Preserves `decisions:reference-sources-are-preserved-write-once`, keeps `source.md` byte-identical, avoids page-break / margin collisions, needs zero new LaTeX packages, avoids emoji tofu via an inline monochrome TikZ glyph, and makes the link immediately visible on page 1 AND discoverable in `bob ref links`. |
| **6** | Coordinate with `sase-1yx` | **Standardize `agent_url` across `ref/` and `agents/` notes**, keep `agent_url` strictly host-attested (never LLM-authored), and keep all `bob-cli` schema changes additive | Directly matches `sase-1yx`'s trust boundary (`agent-chips.md`), lets `sase-1yx.8` (`#agent_research`) bind `.final` to the exact same `agent:` value, enables an optional passive Ref Card ↔ Agent Card vault cross-link when `agents/<YYYY>/<agent>.md` exists, and respects `decisions:bob-cli-releases-ride-a-daily-train`. |

---

## 1. Critique of the Initial Proposal

### 1.1 Is the Idea Good?

**Yes — unequivocally.** Right now, a research report captured by `research-highlights` lands in `~/bob/ref/chat/<stem>.md` and its companion PDF in Highlights with no clickable bridge back to the SASE run that produced it:

- In the live Bob vault (`~/bob/ref/`), there are **1,597** total reference notes and **898** in `ref/chat/`.
- Only **27** ref notes carry `agent:` at all (**26** in `ref/chat/` from older workflows, plus **1** in `ref/blogs/netclode.md` with `agent: reads.0.final`), **1** carries `research:`, and **0** in `ref/chat/` carry `source_url:`.
- Every single one of those 27 `agent:` values is an unclickable bare string (e.g., `research.2a.final`). Even though Obsidian's Ref Card already surfaces `agent report · research.2a.final` in the byline, Bryan still has to manually hunt down the sidecar repo and agent slug on GitHub whenever he wants to inspect the original prompt, peer researcher reports, commits, or chat transcript.
- Worse, while reading the rendered PDF in Highlights (especially on macOS or iPad), there is **zero** mention of which agent produced the report and no way to jump to the run record.

Adding a first-class, clickable agent provenance link to both the Ref Note and the Ref PDF solves a real daily friction point with minimal surface area.

### 1.2 Four Architectural & Requirement Traps in the Initial Sketch

#### Trap 1: Passing only the SASE agent name to `bob ref create` breaks the SASE / Bob boundary

The cleanest invariant across the entire Bob + SASE ecosystem is stated explicitly in `sase-bob/README.md:29`:

> **bob knows nothing about SASE.** `bob-cli` has zero SASE imports; routing a Bob task to a SASE project is this repo's job.

Resolving a bare agent name like `research.9k.final` to a hosted GitHub URL is **not** a simple string template (`https://github.com/bobs-org/<proj>--agents/blob/main/agents/<name>/README.md`). As verified in `sase/src/sase/sdd/hosted_links.py:182-274` and `sase/src/sase/agents_sync/links.py:20-72`, the real URL depends on **five SASE-owned facts** that `bob-cli` does not and should not know:

1. **Hosted sidecar remote & host:** Different projects live under different GitHub owners (e.g., `bobs-org/bob-cli--agents`, `sase-org/sase--agents`, `bbugyi200/body--agents`) or non-GitHub / local-only remotes where no hosted URL exists.
2. **Default branch:** Resolved from the sidecar repo's actual `origin/HEAD` or configured branch (`main` vs `master`).
3. **Owner identity:** Global agent slugs include `<github_user>.<machine>` (e.g., `bbugyi200.apollo.research.9k.final` vs `bbugyi200.athena.research.9k.final`, or a foreign owner prefix).
4. **Solo vs. Session page layout:** A solo agent lives at `agents/<global>/README.md`, whereas a multi-turn/handed-off session lives at `sessions/<global>.md` (and legacy families at `families/<global>.md`). SASE computes this in `sase_agent_page_path()`.
5. **Sidecar availability:** Some projects (including private life areas or repos without an enabled `agents` sidecar) have **no** hosted sidecar page; SASE already degrades gracefully to emitting a bare name instead of fabricating a dead 404 URL.

If `bob-cli` took only `--agent <name>` and tried to compute the URL, it would either hardcode fragile assumptions that break across projects/hosts/sessions, or shell back out to `sase` — creating a circular `sase → file_hook → bob → sase` dependency and breaking whenever `bob` runs on a host without SASE installed (e.g., standalone macOS).

**Fix:** Keep `bob-cli` 100% SASE-agnostic. SASE resolves the URL locally and passes it across the boundary via hook environment variables; `bob ref create` simply accepts generic `--agent <NAME>` and `--agent-url <URL>`.

#### Trap 2: `-a` and `-A` are already taken on `bob ref create`

Checking `src/native/highlights_ref/create.rs:723-746`:

- `-A, --author <NAME>` — Override the derived author.
- `-a, --audio <PATH>` — Use an explicit companion audio file.

Grabbing `-a` for `--agent` would be a breaking CLI collision (`decisions:bob-cli-releases-ride-a-daily-train`). Because `--agent` and `--agent-url` are overwhelmingly passed by automation (`bob_research_capture`, backfill scripts, future `sase-bob` helpers) rather than typed repeatedly by hand, **long-only `--agent <NAME>` and `--agent-url <URL>`** is cleaner, conflict-free, and consistent with `cli_rules.md` (which reserves short flags for high-frequency interactive options).

#### Trap 3: Do NOT overload `source_url:`

It is tempting to put the agent's GitHub URL into `source_url:` to reuse existing Ref Card and Bob Refs links. That would break four separate contracts:

1. **Deduplication collision:** `source_url` is the canonical URL dedup key in `bob ref create` (`src/native/highlights_ref/sources.rs:132`, `src/native/ref_library/find.rs`, `decisions:reference-ids-follow-file-stems`). If one agent produced two reports, the second capture would falsely collide with the first.
2. **Re-clipping hazard:** `bob ref create <url> -f` treats `source_url` as a clippable web article — re-clipping a GitHub agent page would overwrite a research report PDF with scraped GitHub chrome.
3. **Coexistence with real source URLs:** A single reference note can legitimately have **both** a web `source_url` and a producing `agent` (already seen in the live vault at `~/bob/ref/blogs/netclode.md`, which has `agent: reads.0.final` alongside a web article).
4. **Wrong presentation:** Ref Card renders `source_url` as a bare hostname (`github.com ↗`), which hides both *that* it came from an agent and *which* agent produced it.

**Fix:** Use the dedicated provenance pair `agent` (already supported by Ref Card!) + `agent_url`.

#### Trap 4: The Linked Research Swarm `.linker` vs. `.final` Attribution Bug

This is the single highest-value catch from inspecting the live `bob-cli--research` git history (`d5a96d53`, `d1cc304b`, `0b980e07`) alongside `sase-research-artifacts/src/sase_research_artifacts/provider.py:126-138` and `chezmoi/home/dot_config/sase/sase.yml:207-208`:

1. Bryan's default research swarm snippet `rsa` sets `image=true`, which enables the `.linker` post-processing agent (`research.<id>.linker`).
2. In a linked research swarm, the synthesis lead `research.<id>.final` commits `<stem>__final.md` — which is **excluded** by `research-highlights`'s `!20*/*/*__*.md` glob.
3. Next, `research.<id>.linker` embeds generated figures/audio and commits the canonical `<stem>.md` — which **is** what triggers `research-highlights`!
4. Therefore, `CapturedFileEvent.agent_name` on almost every modern swarm research report is **`research.<id>.linker`**, NOT `research.<id>.final`.
5. Checking SASE's identity facade (`sase.core.agent_identity_facade`), there is **no** per-clan `research.<id>` landing page in the `agents` sidecar — only individual agent pages (`agents/<owner>.research.<id>.<member>/README.md`), session pages (`sessions/<global>.md`), and the top-level `hoods/research/README.md` index.

What is the difference between linking `.final` vs. `.linker`?

- **`.linker`'s page** contains the image/audio linking prompt, the publication commit, and a `## Neighbors` table linking `.final` and every sibling (`cdx`, `cld`, `grk`, `gem`, `image`, `audio`).
- **`.final`'s page** contains the **actual research prompt, synthesis chat transcript, and lead conclusions**, AND also includes the exact same `## Neighbors` table linking every peer researcher plus `.linker`!
- Even better:
  1. Every one of the **26 historical swarm notes** in `~/bob/ref/chat/` records `agent: research.<id>.final` (never `.linker`).
  2. `#bob` fan-out (`sase-bob/src/bob_sase/fanout.py:20-21`) and **`sase-1yx.8`** (`#agent_research`) both define the canonical bound agent of a research swarm as **`research.<id>.final`**. Linking `.final` guarantees that a Ref Note's `agent:` matches the `agents/<YYYY>/<name>.md` note created by `sase-1yx.8`!
  3. **Zero publication race window:** `file_hooks` runs right before `.linker`'s own `publish_committed_agent_hood` background drain (`sase/workflows/commit/workflow.py:385`), so `.linker`'s page can briefly 404 for a few seconds immediately after capture — whereas `.final` already finished and published minutes earlier!

```mermaid
---
title: "Which agent page should a research ref link to?"
accTitle: "Swarm attribution decision for solo agents, unlinked swarms, and linked swarms"
accDescr: "Solo and unlinked swarm commits attribute directly to the committing agent; linked research swarms commit as .linker, so bob_research_capture resolves the .final lead URL and falls back to .linker if lookup is unavailable."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 20
    wrappingWidth: 260
---
flowchart TD
  HOOK["`**research-highlights fires**<br/>Receives AGENT and AGENT_URL`"]
  IS_LINKER{{"`**Is agent a swarm linker?**`"}}
  LEAD_OK{{"`**Does .final URL resolve?**`"}}
  USE_DIRECT["`**Use committing agent**<br/>Solo agent or unlinked .final`"]
  USE_LEAD["`**Link .final lead page**<br/>Matches #bob and sase-1yx.8 bind`"]
  USE_FALLBACK["`**Fallback to .linker page**<br/>Neighbors table links .final`"]
  HOOK -->|"reads env"| IS_LINKER
  IS_LINKER -->|"No (solo or .final)"| USE_DIRECT
  IS_LINKER -->|"Yes (research.ID.linker)"| LEAD_OK
  LEAD_OK -->|"Yes"| USE_LEAD
  LEAD_OK -.->|"No (fail-soft)"| USE_FALLBACK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class HOOK focus
  class IS_LINKER,LEAD_OK decision
  class USE_DIRECT,USE_LEAD,USE_FALLBACK outcome
  class USE_LEAD proposed
  class USE_FALLBACK proposed
```
*Figure 1. Attribution rule in `bob_research_capture`: solo agents and unlinked swarms link directly to the committing agent; linked swarms (`research.<id>.linker`) resolve the `.final` synthesis lead via `sase agent url` and fall back gracefully to `.linker` if lookup is unavailable.*

> **Important nuance:** Do **not** blindly `str.replace(".linker", ".final")` inside the URL string! If `.final` escalated or handed off into a multi-turn session, its hosted path is `sessions/<global>.md` rather than `agents/<global>/README.md`. Resolving `.final` through a tiny local-only `sase agent url <name>` CLI subcommand handles both solo and session paths accurately and fails soft to `SASE_FILE_HOOK_AGENT` / `SASE_FILE_HOOK_AGENT_URL`.

---

## 2. Verified Current State & Governing Decisions

### 2.1 Governing SASE Decisions

Every part of this design respects existing accepted decision records:

- **`decisions:reference-sources-are-preserved-write-once`**: Saved `source.md` bytes under the reference source store must never be mutated to inject an agent banner or frontmatter. PDF agent branding is injected purely at render time via pandoc `--metadata` (just like `bob-listen-uri`).
- **`decisions:card-editors-cover-authored-type-fields`**: Authored type fields require Ref Card `=` editor coverage, while `Role::Derived` importer-owned fields are read-only metadata. Registering `agent` and `agent_url` as `Role::Derived` (`owner: "reference importer"`) in `src/native/props/roles.rs` satisfies this invariant cleanly without adding fake editor actions for immutable run provenance.
- **`decisions:reference-ids-follow-file-stems`** & **`decisions:reference-renames-keep-identity`**: Identity and URL dedup belong to file stems and `source_url`; `agent` / `agent_url` stay strictly orthogonal metadata and survive renames and rereads cleanly.
- **`decisions:references-are-ingested-at-birth`** & **`decisions:reference-parent-is-projected-eagerly`**: Ingest and parent projection already flow from the stamped PDF marker (`highlights_ref/stamp.rs` + `mod.rs`), so adding `agent` and `agent_url` to the PDF marker makes ingest, `bob ref scan`, queued-PDF drain, and `bob ref sync` work uniformly with zero special cases.
- **`decisions:open-pdf-writes-are-coordinated`**: Overwrites (`-f=overwrite`) coordinate via the existing overwrite pipeline (`overwrite.rs`); preserving `agent`/`agent_url` on frozen history notes and updating live marker/frontmatter fits directly into that pipeline.
- **`decisions:code-copy-reads-render-time-catalog`**: `code_catalog.lua` records links at render time; registering the page-1 agent pill link in `code_catalog.lua` keeps `bob ref links` and Highlights link inspection in lockstep with what is drawn in the PDF.
- **`decisions:bob-cli-releases-ride-a-daily-train`**: All `bob-cli` CLI flags, frontmatter fields, PDF marker fields, and `RefRow` JSON keys are **strictly additive** (no breaking `!` contract changes), so daily releases never break `chezmoi`, `bob-plugins`, `bob-mac-capture`, or `sase-1yx`.

### 2.2 Inventory of Ready-to-Reuse Code Across All 6 Repos

| Repository | Existing Infrastructure | Exact Extension Needed |
|---|---|---|
| **`sase`** | `agents_sync/links.py:20` (`resolve_agent_commit_tag`), `sdd/hosted_links.py:81,182` (`HostedLinkResolver.agent_url`), `file_hooks/models.py:15,26` (`CapturedFileEvent.agent_name`), `file_hooks/runner.py:337-339` (`SASE_FILE_HOOK_PROJECT`) | Persist `agent_url: str \| None` on `CapturedFileEvent` + batch JSON; export `SASE_FILE_HOOK_AGENT` and `SASE_FILE_HOOK_AGENT_URL`; expose thin local-only `sase agent url <name>` wrapper around `resolve_agent_commit_tag`. |
| **`chezmoi`** | `home/bin/executable_bob_research_capture:304-392` (reads `SASE_FILE_HOOK_PROJECT`, invokes `bob ref create ...`) | Read `SASE_FILE_HOOK_AGENT` / `SASE_FILE_HOOK_AGENT_URL`; if agent matches `^research\.[^.]+\.linker$`, resolve `.final` via `sase agent url` (fail-soft to `.linker`); pass `--agent` and `--agent-url` to `bob ref create` on both fresh and overwrite paths. |
| **`bob-cli`** | `highlights_ref/create.rs` (`--metadata bob-listen-uri`, `PANDOC_HEADER_INCLUDES`, `PANDOC_CODE_BREAK_FILTER`), `return_links.tex` (Bob pill palette), `mod.rs:287` (`COMMON_USER_FIELDS`), `stamp.rs:90` (`MARKER_EXTRA_ORDER`), `roles.rs:197` (`reference importer`), `overwrite.rs:1521` (`render_frozen_note`), `ref_library/row.rs:11` (`RefRow`), `code_catalog.lua:133`, `link_gate.rs:367` | Add `--agent` / `--agent-url` CLI flags + validation; persist in PDF marker + frontmatter + frozen history + `RefRow` JSON; classify in `roles.rs`; inject Page-1 LaTeX provenance pill via pandoc metadata + `code_catalog.lua`. |
| **`bob-plugins`** | `plugins/bob-ledger-tools/src/249q-plugin-ref-note-card-model.js:5,272-278` (already reads `frontmatter.agent`!), `249r-plugin-ref-note-card-dom.js:64-79`, `249t-plugin-ref-note-card-foot.js:140` | Make byline agent item clickable when `agent_url` is a valid `http(s)://` URL; add `agent` & `agent_url` to `REF_NOTE_CARD_MANAGED_KEYS` and `where` (`"byline"`); optionally cross-link `agents/<YYYY>/<agent>.md` if present in metadata cache. |
| **`bob-mac-capture`** | `Sources/RefsCore/RefsDecoding.swift`, `RefsModel.swift`, `RefsCopy.swift`, `Sources/BobMacCapture/Refs/RefsInspectorView.swift`, `RefsActionsMenu.swift`, `RefsCopyCardView.swift` | Decode additive `agent` and `agent_url`; render clickable agent link in Inspector; add **Open Agent Page** to `⌘K` Actions menu; add **Agent page** + **Agent name** rows to `⌘Y` Copy card. |
| **`sase-bob` / `sase-1yx`** | `sase-bob/src/bob_sase/fanout.py:20-21` (lead is `.final`), `bob-cli/src/native/agents/model.rs:365` (`AgentFacts`), `bob-plugins/.../142n-agent-card-model.js:40` | Align on shared `agent_url` key name across `ref/` and `agents/` notes; post coordination note on `sase-1yx` / `sase-1yx.8`. |

---

## 3. Recommended End-to-End Architecture

### 3.1 Clean Boundary & Data Flow

Instead of coupling `bob-cli` to SASE internals, every layer owns strictly what it already knows:

| Stage | Owner | Input | Output / Contract |
|---|---|---|---|
| **1. URL Resolution** | `sase` (`file_hooks/commit.py` / `dispatch.py`) | Committing agent name + repo checkout root (`sase/repos/research`) | Calls existing local-only `resolve_agent_commit_tag(agent_name, cwd=repo_root)` (or parses the `SASE_AGENT` commit footer it just wrote). Stores `agent_name` and `agent_url` (nullable `https://...` URL, `None` if sidecar disabled/unhosted) in `CapturedFileEvent` and the batch JSON. |
| **2. Env Export** | `sase` (`file_hooks/runner.py`) | Persisted batch JSON | Sets `SASE_FILE_HOOK_AGENT` (when `agent_name` is non-empty) and `SASE_FILE_HOOK_AGENT_URL` (when `agent_url` is non-empty) alongside `SASE_FILE_HOOK_PROJECT`, popping stale inherited env values first. |
| **3. Swarm Lead Adapter** | `chezmoi` (`bob_research_capture`) | `SASE_FILE_HOOK_PROJECT`, `SASE_FILE_HOOK_AGENT`, `SASE_FILE_HOOK_AGENT_URL`, target path | If `agent` matches `^research\.[^.]+\.linker$`, invokes `sase agent url <lead> --cwd <repo_dir>` to get the `.final` URL (solo or session). On success, uses `(.final, lead_url)`; on any failure, fails soft to `(SASE_FILE_HOOK_AGENT, SASE_FILE_HOOK_AGENT_URL)`. Appends `--agent <name>` and (if URL present) `--agent-url <url>` to `bob ref create`. |
| **4. Ingestion & PDF Render** | `bob-cli` (`bob ref create`, `stamp`, `sync`, `overwrite`, `ref_library`) | Generic `--agent <NAME>` and `--agent-url <URL>` | Validates `--agent-url` is `http://` or `https://`; passes `--metadata bob-agent-name` / `bob-agent-url` to pandoc (rendering the Page-1 pill without touching `source.md`); stamps `agent` and `agent_url` into the PDF page-1 marker; writes `agent:` and `agent_url:` into Ref Note YAML frontmatter; exposes both on `RefRow` JSON. |
| **5. Read-Only Surfaces** | `bob-plugins` (`Ref Card`), `bob-mac-capture` (`Bob Refs`), Highlights / Preview | Ref Note frontmatter, `bob ref list/show -f json`, rendered PDF | Ref Card renders clickable byline link; Mac Bob Refs renders Inspector link + `⌘K` Open Agent Page + `⌘Y` Copy items; Highlights/Preview renders clickable Page-1 PDF pill. |

### 3.2 SASE Layer Details (`sase`)

1. **`CapturedFileEvent` (`sase/src/sase/file_hooks/models.py:15-55`)**:
   - Add `agent_url: str | None = None` alongside `agent_name: str | None = None`.
   - Serialize `"agent_url": self.agent_url` in `to_dict()` / batch JSON so replayed or deferred hook batches retain the exact URL captured at commit time.
2. **Capture (`sase/src/sase/file_hooks/commit.py` / `dispatch.py`)**:
   - At capture time, `sase/src/sase/agents_sync/links.py:20` already provides `resolve_agent_commit_tag(agent_name, cwd=repo_root)` — which works from sidecar checkouts via `resolve_checkout_anchor`, respects solo vs. session paths via `sase_agent_page_path`, and returns either `[global_name](https://...)` or plain `global_name` (when no hosted sidecar exists).
   - Extract the URL via a tiny shared helper `resolve_agent_url(agent_name, cwd=repo_root) -> str | None` (reusing `HostedLinkResolver.agent_url` directly so there is no Markdown-parsing round-trip, and returning `None` cleanly whenever the project has no hosted `agents` sidecar).
   - **Zero network I/O:** Everything reads local git config / sidecar checkout state, adding `<5 ms` to commit capture.
3. **Hook Runner (`sase/src/sase/file_hooks/runner.py:336-345`)**:
   ```python
   child_env.pop("SASE_FILE_HOOK_AGENT", None)
   child_env.pop("SASE_FILE_HOOK_AGENT_URL", None)
   if agent_name:
       child_env["SASE_FILE_HOOK_AGENT"] = agent_name
   if agent_url:
       child_env["SASE_FILE_HOOK_AGENT_URL"] = agent_url
   ```
   - Also display `agent_url` (when present) in `runner.py` hook run logs for easy debugging.
4. **Thin CLI helper: `sase agent url <NAME> [--cwd <DIR>]`**:
   - Prints the resolved `https://...` URL on stdout (exit 0) or exits non-zero silently if no hosted sidecar URL exists.
   - Serves three jobs cleanly:
     1. Lets `bob_research_capture` resolve `research.<id>.final` (including session pages!) without duplicating SASE logic.
     2. Lets Bryan or a script backfill historical `ref/chat/` notes accurately from git commit footers.
     3. Useful standalone CLI utility across `sase-bob`, shell aliases, and future `sase-1yx` helpers.

### 3.3 Hook Adapter Details (`chezmoi/home/bin/executable_bob_research_capture`)

In `bob_research_capture`, both the fresh capture path (`L333`) and the overwrite/reread path (`L380`) should forward the resolved provenance:

```python
LINKER_RE = re.compile(r"^(research\.[^.]+)\.linker$")

def resolve_hook_agent(repo_dir: Path) -> tuple[str | None, str | None]:
    agent = os.environ.get("SASE_FILE_HOOK_AGENT", "").strip() or None
    agent_url = os.environ.get("SASE_FILE_HOOK_AGENT_URL", "").strip() or None
    if not agent:
        return None, None
    match = LINKER_RE.match(agent)
    if match:
        lead = f"{match.group(1)}.final"
        lead_url = try_sase_agent_url(lead, cwd=repo_dir)
        if lead_url:
            return lead, lead_url
        # Fail-soft: keep the committing .linker agent & URL (whose Neighbors
        # table still links .final), never drop provenance or fail capture!
    return agent, agent_url
```

Key reliability properties:
- **Never breaks capture:** If `sase` is missing from `PATH`, times out (cap at 3s), or returns non-zero, the hook falls back cleanly to `(SASE_FILE_HOOK_AGENT, SASE_FILE_HOOK_AGENT_URL)` and still creates the ref note and PDF.
- **No-op on non-URL sidecars:** If `agent` is set but `agent_url` is `None` (e.g., private project without a hosted `agents` sidecar), it still passes `--agent <name>` without `--agent-url`, preserving the agent name without fabricating a dead link.

### 3.4 `bob-cli` Data Model, Marker, Sync, and Overwrite Contracts

#### CLI Flags (`src/native/highlights_ref/create.rs`)

- `--agent <NAME>`: Optional producing agent name (trimmed; blank values rejected with exit 2). Accepted on **all** `bob ref create` routes (Markdown, PDF, URL, vault snapshot, etc.) so manual and scripted workflows behave consistently.
- `--agent-url <URL>`: Optional hosted agent page URL. Validated strictly as an `http://` or `https://` URL (rejecting `javascript:`, `file:`, blank strings, or whitespace/control chars with exit 2).
- **Standalone `--agent-url` without `--agent`:** Permitted (rare manual invocation) — Ref Card and PDF pill derive a clean fallback label (`agent page ↗` or the last meaningful path segment), though `--agent` + `--agent-url` together is the standard pair.
- **Dry-run & JSON output (`-d`, `-j`):** Print `agent:` and `agent_url:` lines in dry-run summaries and include additive `agent` / `agent_url` fields in JSON create output.

#### Frontmatter Schema & Property Roles

Example Ref Note frontmatter (keeping the exact v2 ref note convention — **all provenance in frontmatter, never injected as raw Markdown lines above `## Highlights`**):

```yaml
---
type: ref
ref_type: chat
parent: "[[bob-cli]]"
agent: research.9k.final
agent_url: https://github.com/bobs-org/bob-cli--agents/blob/main/agents/bbugyi200.apollo.research.9k.final/README.md
created: 2026-12-17
highlights_pdf: "[[lib/chat/my_report.pdf]]"
highlights_source: "[[xlib/chat/my_report/source.md]]"
---
```

Three exact plumbing updates make this first-class across the whole `bob` CLI:

1. **`COMMON_USER_FIELDS`** (`src/native/highlights_ref/mod.rs:287`): Add `"agent"` and `"agent_url"`.
2. **`MARKER_EXTRA_ORDER`** (`src/native/highlights_ref/stamp.rs:90`): Add `"agent"` and `"agent_url"` right next to `"author"` / `"source_url"`.
   - **Why both?** Putting them in `COMMON_USER_FIELDS` + `MARKER_EXTRA_ORDER` means `bob ref sync` round-trips them between the PDF page-1 marker and the Ref Note frontmatter **without** emitting noisy `highlights_marker_fields: [agent, agent_url]` declarations!
   - Also handles queued/deferred PDFs (`-k`, busy-lock retries, `bob ref scan`): the PDF marker itself carries `agent` and `agent_url`, so later ingestion reproduces the exact frontmatter even after the calling hook process is gone.
3. **Property Roles (`src/native/props/roles.rs:192-205`)**: Register `"agent"` and `"agent_url"` under `Role::Derived` (`owner: "reference importer"`, description: *"The reference importer records the producing agent and its hosted page URL."*).
   - Satisfies `decisions:card-editors-cover-authored-type-fields` (no `=` editor op required; `bob props audit` stays green).

#### Overwrite (`-f=overwrite`) and Reread (`-f`) Semantics

Verified against `src/native/highlights_ref/overwrite.rs:1521` (`render_frozen_note`):

- **Frozen history archive (`ref_history/`):** `render_frozen_note` MUST preserve the prior reading's `agent` and `agent_url` on the archived note so historical revisions remember *which* agent generated *that* revision!
- **Live replacement (`-f=overwrite`):**
  - If `--agent` / `--agent-url` are passed on the overwrite call (the normal `bob_research_capture` re-run after a report revision), the new agent/URL replaces the live note's frontmatter, PDF marker, and Page-1 PDF pill.
  - If `--agent` / `--agent-url` are **omitted** on a manual `bob ref create ... -f=overwrite` (e.g., Bryan manually re-rendering a report's PDF after tweaking layout), **inherit** the existing note's `agent` and `agent_url` so manual re-renders never accidentally erase agent provenance!
- **Reread (`-f` creating `<stem>__v2`):** Carry explicit flags to the new reading if passed; if omitted on a manual reread of an agent report, inherit `agent` / `agent_url` unless cleared.

#### `RefRow` JSON & CLI Queries (`src/native/ref_library/row.rs:11`)

Add two strictly additive optional fields (`skip_serializing_if = "Option::is_none"`):

```rust
#[serde(skip_serializing_if = "Option::is_none")]
pub(crate) agent: Option<String>,
#[serde(skip_serializing_if = "Option::is_none")]
pub(crate) agent_url: Option<String>,
```

- Automatically surfaces in `bob ref list -f json` and `bob ref show <ref> -f json`.
- `bob ref show <ref>` (human output) displays an `Agent:` line with both name and URL when present.
- Unlocks **Mac Bob Refs** immediately with zero breaking changes to older clients.

---

## 4. Visual & UX Design — Intuitive, Reliable, and Beautiful

A provenance link succeeds when it feels **effortlessly native** on every reading surface: unmistakably clickable when you want it, quiet and unobtrusive when you are reading.

### 4.1 Surface 1: Obsidian Ref Card (`bob-plugins`)

Today, `plugins/bob-ledger-tools/src/249q-plugin-ref-note-card-model.js:272-278` already builds:
```js
const agent = refNoteCardOneLine(frontmatter.agent);
if (agent) byline.push(Object.freeze({ kind: "agent", text: `agent report · ${agent}` }));
```
and `249r-plugin-ref-note-card-dom.js:64-79` renders `kind === "source"` as `<a class="bob-ref-card-byline-source">` and everything else as a plain `<span>`.

**Upgraded Ref Card Design:**

```text
┌──────────────────────────────────────────────────────────────────────────┐
│  REF · CHAT · bob-cli                                   [Read PDF] [≡]  │
│  Linking Reference Notes and PDFs to SASE Agent Sidecar Pages           │
│  ◉ research.9k.final ↗  ·  Dec 17, 2026                                 │
│                                                                          │
│  [12 highlights]   [4 notes]   [Managed ▾]                              │
└──────────────────────────────────────────────────────────────────────────┘
```
*(In the actual UI, `◉` is a crisp 12×12 monochrome stroke robot icon `--bob-anatomy-glyph-agent` matching Bob's anatomy icon language — clean, sharp at Retina DPI, zero loud emoji color clash — followed by monospace-tinted `research.9k.final ↗` in Bob's link accent color.)*

Concrete changes in `bob-plugins`:

1. **Model (`249q-plugin-ref-note-card-model.js`)**:
   - Validate `frontmatter.agent_url` with the same safe `http:`/`https:` parser used by `refNoteCardSourceUrl` (call it `refNoteCardAgentUrl`).
   - Emit `{ kind: "agent", text: agent, href: agentUrl || null, label: agent ? `Open SASE agent ${agent}` : "Open SASE agent page" }` when either `agent` or `agentUrl` is present.
   - **Why drop the verbose `"agent report · "` prefix when the icon is present?** The compact robot glyph + `research.9k.final ↗` saves 15 characters of horizontal width on narrow panes, reads instantaneously, and aligns visually with the compact `<hostname> ↗` source link right beside it when both exist (e.g., `blog.example.com ↗ · [robot] reads.0.final ↗`).
   - **Graceful legacy degradation:** On the 27 existing notes with `agent:` and no `agent_url:`, it renders `[robot] research.2a.final` as a muted non-link `<span>` (identical ergonomics, zero dead links).
2. **DOM & CSS (`249r-plugin-ref-note-card-dom.js` + Ref Card stylesheet)**:
   - Render `<a class="bob-ref-card-byline-agent" href="..." target="_blank" rel="noopener noreferrer">` mirroring `.bob-ref-card-byline-source` (`text-decoration: none` at rest, subtle underline + accent shift on hover, keyboard focus ring, `aria-label` naming the agent).
   - Provide a crisp tooltip (`title="Open SASE agent sidecar page on GitHub"`).
3. **Managed Drawer Folding (`249q` + `249t-plugin-ref-note-card-foot.js:140`)**:
   - Add `agent: true` and `agent_url: true` to `REF_NOTE_CARD_MANAGED_KEYS` (`249q:5-19`).
   - Add `agent: "byline"` and `agent_url: "byline"` to the `where` map in `249t-plugin-ref-note-card-foot.js:133-146` (right beside `source_url: "byline"`).
   - **Result:** The `-0` Properties cabinet never shows a noisy raw 110-character GitHub URL in the primary authored property grid; it cleanly folds under **Managed** with a `byline` placement badge explaining where it is displayed!
4. **Source Mode / Mobile Fallback (automatic, zero code):**
   - In Obsidian Mobile or raw Properties view (without Ref Card), Obsidian natively detects `agent_url: https://...` as a clickable external URL property.
5. **Optional `sase-1yx` Synergy — Passive Local Agent-Note Cross-Link:**
   - When `agent` is set, Ref Card can check Obsidian's in-memory metadata cache for `agents/<YYYY>/<agent>.md` (zero I/O, zero spawning). If a matching `sase-1yx` Agent Note exists in the vault, show a tiny secondary internal link chip (`note`) right beside the external sidecar link (`[robot] research.9k.final ↗ · note`). That gives Bryan *both* the local Bob Agent Card and the hosted GitHub run page in one glance.

### 4.2 Surface 2: Ref PDF (`bob-cli` Pandoc/LaTeX Pipeline)

Bryan specifically asked: *"The ref PDF should also contain a link somewhere to this agent sidecar page!"*

Where should it go so it is **immediately discoverable**, **impossible to collide with content**, **consistent with Bob's PDF typography**, and **respects write-once `source.md`**?

**Placement: Centered provenance pill directly beneath the Page-1 title block, immediately above `Contents` (or the opening paragraph when there is no TOC).**

```text
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

              Linking Reference Notes and PDFs to SASE Agent
                               Sidecar Pages

                   ╭───────────────────────────────────╮
                   │  [🤖]  research.9k.final  ↗       │   ← clickable \href
                   ╰───────────────────────────────────╯

  Contents
  1  Executive Summary & Verdict ...................................... 1
  2  Critique of the Initial Proposal ................................. 2
  ...
```

Why this placement beats every alternative:

- **Beats page footers / running headers:** Running footers repeat on every page (visual clutter), risk colliding with page numbers (`1 / 14`) or long titles (`note.tex:272`), and are awkward click targets in Highlights' macOS/iPad chrome where bottom bars overlay the lower margin.
- **Beats end-of-document colophon:** On a 15-page research report, nobody scrolls to page 15 just to jump back to the agent run while reading the executive summary.
- **Beats mutating `source.md`:** Directly honors `decisions:reference-sources-are-preserved-write-once`; `source.md` stays byte-for-byte identical to the research repo commit.
- **Matches Bob's existing PDF visual system 100%:** `src/native/highlights_ref/return_links.tex` **already** loads `tikz` and defines Bob's exact pill palette:
  - `BobPillFill` (`#EEF3FA`)
  - `BobPillRule` (`#C9D7EA`)
  - `BobLinkInk` (`#2F5E96`)
  - `BobMuted` (`#6E7781`)
  And `src/native/highlights_ref/render_tex.rs:84,134,152` confirms `tikz.sty`, `hyperref.sty`, and `etoolbox.sty` are **all already required in `RENDER_TEX_PACKAGES`** — **zero new TeX Live dependencies!**

#### Exact LaTeX Implementation Sketch (Zero Emoji Tofu, Clean `pdftotext`)

Never emit Unicode `🤖` into LaTeX — DejaVu Serif/Sans lacks color emoji and falls back to tofu or oversized bitmap glyphs. Instead, draw a crisp 6-primitive monochrome TikZ robot icon (just like `\BobStOpen` in `note_snapshot/note.tex:57`), which renders razor-sharp vector geometry at any zoom and stays invisible to `pdftotext` / Highlight text selection:

```latex
\newcommand{\BobAgentGlyph}{%
  \tikz[baseline=-0.35ex, line width=0.55pt, color=BobLinkInk]{%
    \draw[rounded corners=0.9pt] (0,0) rectangle (0.78em,0.62em);%
    \draw (0.39em,0.62em) -- (0.39em,0.82em);%
    \fill (0.39em,0.86em) circle (0.07em);%
    \fill (0.25em,0.34em) circle (0.07em);%
    \fill (0.53em,0.34em) circle (0.07em);%
    \draw (0.25em,0.16em) -- (0.53em,0.16em);%
  }%
}
\newcommand{\BobAgentPill}[2]{%
  \begin{center}\vspace{-0.8\baselineskip}%
  \BobLinkAnchor{bob-link-1}%
  \href{#2}{\tikz[baseline=(p.base)]\node[%
    fill=BobPillFill, draw=BobPillRule, line width=0.45pt,%
    rounded corners=3pt, inner xsep=6pt, inner ysep=2.6pt,%
    font=\sffamily\footnotesize\color{BobLinkInk}%
  ](p){\BobAgentGlyph\hspace{0.45em}\texttt{#1}\hspace{0.35em}$\nearrow$};}%
  \vspace{0.35\baselineskip}\end{center}%
}
```

Wiring in `src/native/highlights_ref/create.rs:7948`:

1. **Pass metadata to pandoc** (mirroring `bob-listen-uri` right beside it):
   ```rust
   .args(agent_name.into_iter().flat_map(|name| {
       ["--metadata".to_string(), format!("bob-agent-name={name}")]
   }))
   .args(agent_url.into_iter().flat_map(|url| {
       ["--metadata".to_string(), format!("bob-agent-url={url}")]
   }))
   ```
2. **Emit right after `\maketitle`:** Inject `\usepackage{etoolbox}\apptocmd{\maketitle}{\BobAgentPill{<escaped-name>}{<escaped-url>}}{}{}` in `header-includes` ONLY when `agent_url` is present (and render a quiet non-linked `\BobAgentBadge{<escaped-name>}` if only `--agent` is provided without a URL).
   - Special LaTeX characters in agent names (`_` in rare slugs, `#`, `%`) are properly LaTeX-escaped in Rust before emitting (`\detokenize` / existing escaping helper); URLs use `\href{...}` with pandoc/hyperref-safe percent-encoding (`%` / `#` escaped).
   - **Lone-H1 / untitled Markdown fallback:** Verify `PANDOC_CODE_BREAK_FILTER` always emits `\maketitle` when `title` metadata is set (it does: `create.rs:7911` always passes `--metadata title=<plan.title>`).
3. **Link Gate & Code Catalog Parity (`decisions:code-copy-reads-render-time-catalog`)**:
   - **`link_gate.rs:367`** already classifies `http://` and `https://` as `LinkClass::OkUri`, so the pill's `\href` passes the link gate with zero bypasses.
   - **`code_catalog.lua:133`** should read `meta["bob-agent-url"]` and `meta["bob-agent-name"]` in `Meta(meta)` and reserve entry `1` (`bob-link-1`, label = `agent:<name>`, url = `<agent_url>`) while shifting body link indices by `+1`. Result: `bob ref links <ref>` lists the agent sidecar link on page 1 alongside every other external link in the PDF!
4. **Non-Markdown PDF Routes (`create.rs`):**
   - **Pre-existing local/downloaded PDFs (`bob ref create paper.pdf --agent ... --agent-url ...`)**: Stamp `agent` and `agent_url` into the PDF page-1 marker and Ref Note frontmatter, **without** overlaying visual ink on top of an arbitrary third-party PDF's margins (which risks colliding with academic title blocks or arXiv stamps).
   - **Web-article HTML clips (`clip_adapter`)**: Optional small follow-up — pass `agent` + `agent_url` into the HTML header template to render the identical muted byline pill beneath the article title.

### 4.3 Surface 3: Mac Bob Refs (`bob-mac-capture`)

Because `RefRow` exposes additive `agent` and `agent_url`, `bob-mac-capture` gets a complete, native macOS experience with ~40 lines of Swift:

1. **Decoding (`Sources/RefsCore/RefsDecoding.swift`, `RefsModel.swift`)**: Decode optional `agent: String?` and `agentURL: URL?` (`agent_url`).
2. **Inspector (`Sources/BobMacCapture/Refs/RefsInspectorView.swift`)**: Show the same crisp clickable agent badge (`🤖 research.9k.final ↗` via SF Symbol `cpu` or `sparkles` / custom stroke glyph) in the inspector metadata strip; clicking opens the hosted GitHub sidecar page in the default browser.
3. **`⌘K` Actions Menu (`Sources/BobMacCapture/Refs/RefsActionsMenu.swift`)**: Add **Open Agent Page** right below **Open Source URL** whenever `agentURL != nil`.
4. **`⌘Y` Copy Card (`Sources/RefsCore/RefsCopy.swift`, `RefsCopyCardView.swift`)**: Add **Agent page** (`agent_url`) and **Agent name** (`agent`) copy rows when present.

---

## 5. `sase-1yx` Alignment & Proposed Bead Notes

Inspecting `sase-1yx`, `sase-1yx.6`, `sase-1yx.8` (`IN_PROGRESS`), `sase-1yx.10`, `plan:202612/bob_loop_umbrella.md`, `bob-cli/src/native/agents/model.rs:365`, and `bob-plugins/.../142n-agent-card-model.js:40` reveals **five direct touchpoints** between `^link-ref-note-to-agent` and the `sase-1yx` Bob ↔ SASE agent loop:

### 5.1 Touchpoint Analysis

1. **Shared `agent_url` Frontmatter Key Across `ref/` and `agents/` Notes:**
   - `sase-1yx`'s `agents/<YYYY>/<name>.md` notes (`AgentFacts` in `src/native/agents/model.rs:365`) already use `agent:` for the agent name, but do **not** yet store `agent_url:` (and `142n-agent-card-model.js:40` currently offers `o Open note` rather than an external sidecar jump).
   - Adopting the **exact same key name `agent_url`** on `ref/` notes now gives `sase-1yx` a single, consistent vault-wide vocabulary if/when `agents/` notes also store their sidecar URL (`o Run ↗` on Agent Card).
2. **Exact `.final` Lead Alignment with `sase-1yx.8` (`#agent_research`):**
   - `sase-1yx.8` explicitly specifies: *"Bind the swarm lead only. Its canonical report goes into the existing research-highlights / `#ref` flow."*
   - Without our `.linker` → `.final` resolution in `bob_research_capture`, the Ref Note produced by `research-highlights` would have `agent: research.<id>.linker` while `sase-1yx.8`'s bound Agent Note would be `agents/<YYYY>/research.<id>.final.md` — breaking the 1:1 join between them!
   - With `.linker` → `.final` resolution, **both** the Ref Note and the Agent Note agree on `agent: research.<id>.final`.
3. **Trust Boundary Parity (Host-Attested Only):**
   - `sase-1yx` enforces a strict rule that host-attested provenance fields (`host_outcome`, `host_commits`, `host_artifacts`, etc.) are computed exclusively by the SASE host and never trusted from LLM output.
   - Our design preserves that exact boundary: `SASE_FILE_HOOK_AGENT` and `SASE_FILE_HOOK_AGENT_URL` are derived solely from SASE's own commit metadata and local `HostedLinkResolver` — the LLM never chooses or writes its own `agent_url`.
4. **Private Life Areas (`body 🔒`, `cash 🔒`, `love 🔒`):**
   - `sase-1yx` enforces strict privacy for life-area projects. Because `resolve_agent_url` returns `None` when a project has no hosted `agents` sidecar (and because Ref Notes stay inside Bryan's private Bob vault, never leaking back out to public repos), private projects degrade safely to `agent:`-only (or nothing) with zero fabricated URLs and zero leakage.
5. **Additive Release-Train Safety (`sase-1yx` Rule 7 & `decisions:bob-cli-releases-ride-a-daily-train`):**
   - Every addition to `bob-cli` (`--agent`, `--agent-url`, marker fields, `RefRow` fields, `roles.rs`) is strictly additive. Older `bob` binaries simply aren't invoked with `--agent` until `bob_research_capture` gates or updates after `bob-cli` ships on the daily train.

### 5.2 Ready-to-Post Coordination Note for `sase-1yx` / `sase-1yx.8`

*(Left as a ready-to-post draft below rather than mutating live beads during independent research; once Bryan approves the design, post this on `sase-1yx` and/or `sase-1yx.8`.)*

> **Draft note for `sase-1yx` / `sase-1yx.8`:**
> Designing `^link-ref-note-to-agent` (Ref Note + Ref PDF → SASE agent sidecar page). Four alignment points with `sase-1yx` / `sase-1yx.8` (`#agent_research`):
> 1. **Shared key name:** Ref notes will use `agent:` (existing) + `agent_url:` (host-resolved hosted GitHub sidecar URL, `Role::Derived`, never LLM-authored). Recommend `sase-1yx` adopt the same `agent_url` key name if/when `agents/<YYYY>/<name>.md` notes add a sidecar link.
> 2. **Swarm lead parity:** `bob_research_capture` will attribute linked research swarms (`research.<id>.linker` commits) to `research.<id>.final` (resolved via `sase agent url`, failing soft to `.linker`), so the `#ref` note's `agent:` matches the `.final` lead bound by `sase-1yx.8` / `sase-bob/fanout.py` 1:1.
> 3. **Passive cross-link:** Obsidian Ref Card can passively detect `agents/<YYYY>/<agent>.md` in the metadata cache and show a quiet local Agent Note link beside the external sidecar link.
> 4. **Strictly additive contracts:** All `bob ref create` flags (`--agent`, `--agent-url`), PDF marker fields, and `RefRow` JSON keys are additive and keep `bob-cli` SASE-agnostic.

---

## 6. Failure Modes, Edge Cases, and Backfill Path

| Edge Case / Failure Mode | How the Design Handles It |
|---|---|
| **Project has no hosted `agents` sidecar** (disabled, local-only bare repo, non-GitHub remote, detached HEAD) | `resolve_agent_url` returns `None`. `SASE_FILE_HOOK_AGENT` is still exported; `SASE_FILE_HOOK_AGENT_URL` is omitted. Ref Note gets `agent: <name>` only; Ref Card renders plain-text badge; PDF renders either a quiet non-linked badge or nothing — **zero broken 404 URLs**. |
| **Background publication race** (`publish_committed_agent_hood` runs asynchronously right after `file_hooks`) | For linked swarms, linking `.final` completely eliminates the race (`.final` already published minutes earlier). For solo agents or unlinked `.final`, `resolve_agent_url` is deterministic from local git/identity state, so the URL becomes live within seconds once the background publication queue drains — no polling or blocking in the hook. |
| **Multi-turn / handed-off session agent** | Both SASE's `CapturedFileEvent` capture and `sase agent url <name>` call `HostedLinkResolver.agent_url` (`sase_agent_page_path`), which emits `sessions/<global>.md` rather than `agents/<global>/README.md`. Never hardcoded as a URL string replacement. |
| **Legacy 27 vault notes with `agent:` but no `agent_url:`** | Ref Card renders non-link muted badge; `bob ref sync` preserves `agent:` without warning; `bob props audit` stays green because `agent` is `Role::Derived`. |
| **Manual `-f=overwrite` without `--agent` flags** | Inherits the existing Ref Note's `agent` and `agent_url` so a layout re-render never wipes provenance. Explicit `--agent` / `--agent-url` replaces them, and `render_frozen_note` preserves the old values on the `ref_history/` snapshot. |
| **Queued PDF / locked Highlights file (`-k`, busy-lock retry)** | `agent` and `agent_url` are stamped into the PDF page-1 marker (`MARKER_EXTRA_ORDER`), so when `bob ref scan` drains the PDF later, it ingests the exact same frontmatter without needing the hook environment. |
| **Special characters in agent names or URLs** | CLI rejects non-`http(s)` URLs and control/whitespace characters. LaTeX emitter properly escapes agent names (`_`, `#`, `%`, `&`) and URL-encodes hyperref targets. Ref Card strictly validates `http:`/`https:` before rendering `<a href>`. |
| **Version skew during rollout** (new `chezmoi` hook vs. older `bob` binary on a second machine) | `bob_research_capture` can either ship after the `bob-cli` daily train lands on both machines or feature-probe `bob ref create --help` (cached/cheap) before appending `--agent`/`--agent-url`, guaranteeing zero broken captures during rollout. |

### Optional Historical Backfill (Post-Launch Follow-Up)

Once the live pipeline ships, existing notes in `~/bob/ref/chat/` that came from `bob-cli--research` (or other `--research` sidecars) can be backfilled safely via a one-off script:

1. Walk git commits in each `--research` sidecar repo and parse trailing `SASE_AGENT` commit footers (`sase/agents_sync/links.py:parse_trailing_commit_tag_values`), which already contain `[global_name](https://...)` for every modern agent commit!
2. Apply the same `.linker` → `.final` rule via `sase agent url`.
3. Update matching Ref Notes' YAML frontmatter (`agent:` + `agent_url:`) — and optionally re-stamp/re-render PDFs only on demand (`bob ref create ... -f=overwrite`) rather than mass-rewriting 898 PDFs.

---

## 7. Alternatives Considered & Why Rejected

| Alternative | Verdict | Why Rejected |
|---|---|---|
| **A. Pass only `-a <name>` to `bob ref create` and resolve URL inside `bob-cli`** (initial sketch) | Rejected | Violates *"bob knows nothing about SASE"* (`sase-bob/README.md:29`), collides with `-a/--audio`, breaks across orgs/hosts/sessions/private projects, and creates a circular `sase → hook → bob → sase` dependency. |
| **B. Reuse `source_url:` for the agent's GitHub URL** | Rejected | Breaks URL deduplication (`decisions:reference-ids-follow-file-stems`), turns `bob ref create <url> -f` into a destructive GitHub HTML scrape, cannot coexist with a real article `source_url` (e.g., `netclode.md`), and displays as generic `github.com ↗`. |
| **C. Inject a Markdown link banner directly into `source.md` or Ref Note body** | Rejected | Violates `decisions:reference-sources-are-preserved-write-once` (mutates write-once source bytes) and violates v2 Ref Note layout (provenance lives in frontmatter + Ref Card, never above `## Highlights`). |
| **D. Link to `.linker` directly without resolving `.final`** | Rejected | Sends Bryan to the mechanical image/audio-linking wrapper instead of the actual research synthesis chat, diverges from all 26 existing `ref/chat/` notes, mismatches `#bob` and `sase-1yx.8`'s `.final` binding, and hits the post-commit publication race window. |
| **E. Put the PDF link in the running page footer or end-of-document colophon** | Rejected | Running footers clutter every page and collide with Highlights' bottom UI bar and page counters; end colophons bury provenance on the last page of long reports. Page-1 title-block pill is immediately visible, clean, and zero-collision. |
| **F. Dedicated `bob-sase` wrapper binary for `bob ref create`** | Rejected | Over-engineered; `bob_research_capture` in `chezmoi` already exists as the exact glue adapter between SASE file hooks and `bob ref create`. |

---

## 8. Phased Implementation & Rollout Plan

Because `bob-cli` ships on a daily scheduled release train (`decisions:bob-cli-releases-ride-a-daily-train`) and changes span five repos, sequence the rollout so every step is independently shippable and testable:

1. **Phase 1 — `bob-cli` (core schema, PDF pill, marker, JSON):**
   - Add `--agent <NAME>` and `--agent-url <URL>` to `bob ref create` (`create.rs`), with validation, dry-run/JSON preview, and overwrite/reread inheritance.
   - Add `agent` & `agent_url` to `COMMON_USER_FIELDS` (`mod.rs`), `MARKER_EXTRA_ORDER` (`stamp.rs`), `Role::Derived` (`roles.rs`), `render_frozen_note` (`overwrite.rs`), and `RefRow` (`ref_library/row.rs`).
   - Add Page-1 `\BobAgentPill` rendering via `--metadata bob-agent-name` / `bob-agent-url`, reusing `return_links.tex` palette and `etoolbox`/`tikz`/`hyperref`, plus `code_catalog.lua` page-1 link entry (`bob ref links` parity) and unit/golden PDF tests.
   - Wait for the daily release train (or local build) before Phase 3 enables the flags in hooks.
2. **Phase 2 — `sase` (host URL resolution & hook env):**
   - Extract `resolve_agent_url(agent_name, cwd)` from `agents_sync/links.py` / `HostedLinkResolver`.
   - Persist `agent_url` in `CapturedFileEvent` + batch JSON and export `SASE_FILE_HOOK_AGENT` / `SASE_FILE_HOOK_AGENT_URL` in `file_hooks/runner.py`.
   - Add local-only `sase agent url <NAME> [--cwd <DIR>]` CLI command with unit tests covering solo, session, sidecar checkouts, and unhosted/disabled sidecars.
3. **Phase 3 — `chezmoi` (`bob_research_capture`):**
   - Read `SASE_FILE_HOOK_AGENT` + `SASE_FILE_HOOK_AGENT_URL`, resolve `research.<id>.linker` → `research.<id>.final` via `sase agent url` (fail-soft to `.linker`), and forward `--agent` / `--agent-url` to `bob ref create` on both fresh and overwrite captures.
4. **Phase 4 — `bob-plugins` (`Ref Card`) & `bob-mac-capture` (`Bob Refs`):**
   - Upgrade Ref Card (`249q`, `249r`, `249t` + CSS) to render the clickable `[robot] <agent> ↗` byline link, fold `agent`/`agent_url` into `REF_NOTE_CARD_MANAGED_KEYS` (`where: "byline"`), and optionally cross-link existing `agents/<YYYY>/<agent>.md` vault notes. Deploy via `bob plugins sync`.
   - Update `bob-mac-capture` (`RefsDecoding`, `RefsModel`, `RefsInspectorView`, `RefsActionsMenu`, `RefsCopy`, `RefsCopyCardView`) and verify macOS CI green.
5. **Phase 5 — `sase-1yx` Coordination & Optional Backfill:**
   - Post the coordination note on `sase-1yx` / `sase-1yx.8` locking in `agent_url` and `.final` attribution parity.
   - Optionally run a targeted frontmatter backfill for existing `~/bob/ref/chat/` notes from `--research` git commit footers.

---

## 9. Recommended Solution (Summary)

Implement `^link-ref-note-to-agent` as a **clean, boundary-respecting provenance pipeline**:

1. **SASE resolves, Bob stores and renders:** SASE resolves the hosted sidecar URL locally at file-hook capture (reusing `HostedLinkResolver.agent_url`) and exports `SASE_FILE_HOOK_AGENT` + `SASE_FILE_HOOK_AGENT_URL`, plus a tiny `sase agent url <name>` helper.
2. **`bob_research_capture` attributes swarms to `.final`:** On linked swarm commits (`research.<id>.linker`), the hook resolves the `.final` synthesis lead URL (failing soft to `.linker`) so the Ref Note links straight to the synthesis chat, avoids the publication race, and joins 1:1 with `#bob` and `sase-1yx.8`.
3. **`bob ref create` stays SASE-agnostic:** Long-only `--agent <NAME>` and `--agent-url <URL>` stamp both fields into the PDF page-1 marker (`MARKER_EXTRA_ORDER`), ingest them as `Role::Derived` frontmatter (`COMMON_USER_FIELDS`), expose them additively on `RefRow` JSON, preserve them in `ref_history/` overwrites, and render a **Page-1 title-block TikZ/LaTeX provenance pill** (reusing Bob's `return_links.tex` palette, zero `source.md` mutation, registered in `code_catalog.lua`).
4. **Every reading surface feels native and beautiful:** Obsidian's **Ref Card** upgrades its existing `agent` byline slot into a crisp monochrome-icon clickable link and folds both keys under **Managed**; **Mac Bob Refs** exposes the link in the Inspector, `⌘K` Actions menu, and `⌘Y` Copy card; **Highlights** displays the clickable Page-1 PDF pill right beneath the title.
