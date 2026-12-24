# Google Keep `#sase` + `#+<project>` Auto-Pull, Routing, and Agent Stamping

## Executive Summary

**Verdict: Yes — this is a genuinely valuable feature, provided it stays vault-first (riding `sase-bob`'s existing dispatch pipeline unchanged) and adopts eight targeted adjustments that eliminate silent data loss, accidental launches, rate-limit hazards, and Keep-API conflicts.**

The request combines two synergistic capabilities that fit naturally into Bob's existing architecture:

1. **Direct-to-project Keep routing (`#+<project>` alone):** Lets any Google Keep note land directly in its target Obsidian area or project note on manual `bob gkeep pull` instead of funneling through `gkeep_inbox.md` → morning review → `Ctrl+Shift+M`. This mirrors `bob gmail sync`'s `route_prefixes: ["#", "+"]` and reuses `parent_notes::resolve_parent` verbatim.
2. **Hands-free mobile-to-SASE dispatch (`#sase` + `#+<project>`, with optional `#@<machine>`):** Lets Bryan draft a task (with text, checklists, or phone photos) in Google Keep — even offline — and have an always-on host (`athena`) automatically pull it into `<project>.md` as a properly formed `#agent` task with a canonical Zone 4 `sase` fence, let `sase-bob` on the owning machine (`athena` or `apollo`) claim and launch the agent through the exact existing pipeline, stamp the Keep note with the agent's name and launch time, and let a later `bob gkeep pull` archive the stamped note without creating a duplicate.

### Why Vault-First Beats Every Alternative

- **Zero changes in `sase-bob`:** `sase-bob` stays strictly Keep-agnostic (`sase-bob/README.md`: *"sase-bob calls only `bob` verbs"*). Every safety control already built into `sase-bob` — `private_sources`, `allow_public`, `sase_block` two-pass analysis, `$(...)` confirmation gates, `approved_launch`, attachment mirroring, Telegram alerts, Obsidian Agent Cards, `]a` Agent Walk, and `bob agents accept`/`redo`/`drop` — works automatically for Keep-originated tasks.
- **No parallel dispatch system:** Bypassing Obsidian would contradict Bryan's 19:45 requirement (creating tasks in `<project>.md`), discard the Agent Card and `]a` review loop, and duplicate `gkeepapi`, credentials, and rate-limit logic across repos.
- **Clean multi-machine support (`athena` + `apollo`):** Because `athena` is the single Keep poller and `bob-vault-sync` syncs `agents/<YYYY>/<bead>.md` across hosts, `athena` can observe launch timestamps for both `athena` and `apollo` runs from the vault itself and stamp Google Keep from one place.

---

## Critique of the Proposal & Justified Requirement Adjustments

Overall, Bryan's iterative notes converge on a remarkably cohesive UX: disjoint label namespaces (`sase`, `+<project>`, `@<machine>`), alias-aware `+project` injection (`#+tailnet` → `dev.md` + `+tailnet`), and in-Keep visibility of launched agents. However, inspecting `bob-cli`, `sase-bob`, `chezmoi`, `gkeepapi==0.17.1`, and the live Bob vault exposes **eight concrete traps** where taking the raw notes literally would cause data loss, broken recipes, or silent failures.

| # | Requirement in Brief | Trap / Risk Found | Justified Adjustment |
| --- | --- | --- | --- |
| **1** | *"These notes should just be **deleted** by `bob gkeep pull`"* (19:54) | `bob gkeep`'s core safety contract is **"Nothing is ever deleted from Keep."** `gkeepapi`'s `note.delete()` is unrecoverable and `note.trash()` auto-purges after 7 days, permanently breaking the task's `[💡](https://keep.google.com/...)` backlink and destroying any audio/files that stayed in Keep. | **Archive (`note.archived = True`), never delete or trash.** Archiving clears the note from Keep Home identically to deletion while preserving `[💡]` links and Keep Archive safety. Make `bob gkeep pull`'s output unmistakably distinguish `Cleared (already launched — archived, not re-imported)` from new imports. |
| **2** | *"All text after `#+<project>` should be treated as part of the sase block"* (15:21) vs. *"`#@<machine>` and `#+<project>` placed before or after `#sase`"* (19:50) vs. *standalone `#+<project>`* (19:45) | Literally taking everything after `#+<project>` breaks three valid cases: (a) `#+bob #sase #@apollo #plan` would dump `#sase #@apollo` inside the SASE block, causing `sase-bob` Pass 2 syntax refusal; (b) standalone `#+bob Buy milk` (without `#sase`) would lose its task text into a SASE block; (c) an untitled note starting with `#sase #+bob #plan Fix X` leaves zero task title. | **Apply the recipe split *only* when `#sase` is present; strip attached control tags (`#sase`, `#+<project>`, `#@<machine>`) from both halves; hold notes with no task title.** On standalone `#+<project>`, only strip `#+<project>` and route the task (or URL clip) unarmed. |
| **3** | *"Configure default machine in chezmoi to be `athena`"* (19:50) | `agents.writer: athena` and `agents.machines: [athena, apollo]` are **already configured** in `chezmoi/home/dot_config/bob/config.yml` and govern `bob agents`, Capture (`%sase:<machine>`), Obsidian cards, and `sase-bob` (`decisions:machine-owns-agent-request`). | **Reuse `agents.writer` and `agents.machines` as the single source of truth** — do not introduce a duplicate `gkeep.default_machine` setting. Add only a `gkeep.sync:` block (writer pin, enabled toggle, settle window, cadence) in `config.yml`. |
| **4** | *"Automatically pull in Google Keep tasks iff `#sase` and `#+<project>` labels are both found"* | Polling Keep immediately catches **half-typed phone notes** mid-edit (e.g., Bryan taps `#sase` and `#+bob`, then types the recipe 15 seconds later). Furthermore, **shared notes** (`note.shared == true`) could allow an external collaborator to inject `#sase` + `$(...)`. | **Enforce a Keep edit-quiescence settle window** (`now - note.edited >= 60s`, configurable) before auto-pulling, **require real Keep labels (`note.labels`)** rather than raw prose hashtags, and **strictly exclude `shared` and `pinned` notes** from `#sase` auto-dispatch (even with `-S`/`-p`). |
| **5** | Unattended polling host & GPG token locking | `bob tick` runs on `kellys_mbp` (which sleeps with lid closed; `gkeep` is `manual`). On always-on `athena`, default `token_command: pass show gkeep/master_token` fails with `locked` whenever headless `gpg-agent` locks after reboot/TTL — the exact reason `sase_athena.yml` moved its Telegram bot token to a `0600` file. | **Run unattended `bob gkeep sync` exclusively on `athena`** via a `systemd --user` timer (`bob-gkeep-auto.timer`, matching `bob-ref-intake.timer`), using `read_token_unattended()`, status-style 429/offline backoff, and a host-local `0600` master token file (or non-prompting store) on `athena`. |
| **6** | Stamping Keep notes vs. `KeepContent` fingerprinting & Keep `List` notes | Mutating `note.text` changes `KeepContent::fingerprint()`. Without recording the post-stamp fingerprint (`stamped_fp`) in vault-synced receipts, `bob gkeep pull` on the Mac would classify stamped notes as `Revised` and import duplicates. Also, `gkeepapi`'s `List` (checklist) has no writable `.text` field, and unguarded writes risk clobbering concurrent phone edits. | **Record `stamped_fp` in `.bob/gkeep/imports/<tx>.json`** (already allowlisted by `!/.bob/gkeep/imports/*.json` in vault `.gitignore`!), use a **content-guarded `op_stamp`** adapter op that returns server-confirmed post-sync content, stamp `note.text` footer on `Note` and `note.title` on `List`, and treat post-stamp edits (`fp != stamped_fp`) as `revised` so follow-up thoughts are never silently lost. |
| **7** | Stamp timing: when does the agent name exist? | At the moment `bob gkeep sync` writes the task to `<project>.md`, **no bead or agent name exists yet** — `sase-bob` on `athena` (or `apollo`) needs 60–120s to settle, draft the bead, claim the task, and launch. | **Decouple pull and stamp into two idempotent passes of `bob gkeep sync`:** Pass 1 writes the `#agent` task with a minted `^block-id` and leaves the Keep note untouched (`stamp: pending`); Pass 2 watches the vault task + synced `agents/<YYYY>/<bead>.md` and stamps Keep once `launched_at` appears (or `needs_you` gate / `⚠️ AGENT:` refusal). |
| **8** | Keep status-bar badge (`bob gkeep status` / Obsidian footer / Mac Capture) | Today, any non-archived Keep note counts in `keep.pull.total` and lights up the `💡 N` badge in Obsidian and Mac Capture. Leaving stamped Keep notes in Home would nag Bryan all day with false-positive inbox counts. | **Exclude cleanly stamped (`launched`) notes from the urgent `pull.total` badge** (report them separately, e.g., in tooltip/status as `N launched ready to clear on pull`), while still clearing all of them automatically whenever Bryan runs `bob gkeep pull`. |

### Important Critique: Is Stamping Keep Worth the Complexity vs. Immediate Archive + Telegram?

Before committing to Keep-side stamping, Bryan should weigh **two viable variants** of the vault-first architecture:

| Dimension | Option A: Vault-First + Keep Stamping *(Recommended — matches 19:54)* | Option B: Vault-First + Immediate Archive + Telegram Confirmation *(Simpler alternative)* |
| --- | --- | --- |
| **In-Keep visibility** | Card stays in Keep Home wearing `🤖 bob-cli-42 · 2026-12-23 19:56` (or `⚠️ Refused`). Visible in the exact app where the note was written. | Card disappears from Keep Home immediately on pull; confirmation arrives via existing `sase-telegram` push notification on phone (~5s via `athena`). |
| **Keep API write surface** | Adds one new guarded `op_stamp` in `scripts/gkeep_adapter.py` (mutates `note.text` / `note.title`). | Zero new Keep mutations — reuses existing `op_archive` only. |
| **State & receipt complexity** | Receipt tracks `block_id`, `auto_sase`, `stamp_state`, `stamped_fp`, `stamped_agent`, `launched_at`; `bob gkeep pull` has a dedicated clear-only path; requires upgrading `bob` on Mac before turning on stamping. | Existing v1 receipt suffices; `bob gkeep pull` stays completely unchanged for launched notes. |
| **Long notes & checklists** | Bottom footer on a 15-line Keep note may truncate in Keep's 2-column grid (visible on tap); `List` notes stamp `note.title`. | Works identically for notes of any length and checklists. |
| **Keep Home cleanliness** | Launched notes accumulate in Keep Home until Bryan runs `bob gkeep pull`. | Keep Home stays strictly "unhandled items only." |
| **Phasing friendliness** | **Cleanly phaseable:** Phase 1 ships `#+<project>` routing + `bob gkeep sync` intake; Phase 2 adds `op_stamp` + clear-only `pull`. | Can ship as Phase 1 immediately (or remain the permanent behavior if Bryan decides Keep write-back isn't worth the extra state!). |

**Why we still recommend Option A (phased):** Bryan explicitly paused at 19:54 to ask for in-Keep agent stamps because Keep is where he checks whether a phone thought was actually picked up — and with content-guarded `op_stamp` + `stamped_fp` receipts, Option A achieves that ergonomics **without** compromising data safety. Better yet, phasing implementation as **Phase 1 (routing + auto-pull) → Phase 2 (stamping + clear-only pull)** means Bryan can also decide during PlanApproval whether he wants Option A or Option B with zero wasted design effort.

---

## Vault & Fleet Reality Check (Concrete Findings)

Inspecting the actual Bob vault (read-only via `bob query`), `sase project list --json`, `chezmoi`, and `bob-cli` / `sase-bob` source surfaced several concrete details that directly affect implementation and rollout:

### 1. Real Project Routing & Alias Behavior

Currently in Bryan's vault (`bob query`) and live SASE (`sase project list`):

| Keep Label | Vault Resolution (`parent_notes`) | Destination File | `sase-bob` Default Route (no `+proj` in block) | `bob gkeep` Prepend Rule |
| --- | --- | --- | --- | --- |
| `#+sase` | `Stem` (`sase`) | `sase.md` | `+sase` | None needed |
| `#+dev` | `Stem` (`dev`) | `dev.md` | `+dev` | None needed |
| `#+bob` | `Stem` (`bob`) | `bob.md` | `+bob-cli` (via `bob.md` alias `bob-cli`) | None needed |
| `#+bob-cli` | `Alias("bob-cli")` | `bob.md` | `+bob-cli` | Prepends `+bob-cli` (harmless & explicit; skipped if `sase_project: bob-cli` is set on `bob.md`) |
| `#+tailnet` | `Alias("tailnet")` | `dev.md` | **`+dev` (wrong without override!)** | **Prepends `+tailnet` (essential!)** |
| `#+sase_actstat` | `Stem` (`sase_actstat`) | `sase_actstat.md` | `+actstat` (via `bob_sase.routes` in `sase.yml`) | None needed |
| `#+body`, `#+cash`, `#+job`, `#+love` | `Stem` | `<area>.md` | Private `+<area>` (protected by `private_sources`) | None needed |
| `#+sase_bob` | `Stem` (`sase_bob`) | `sase_bob.md` | **WATCH OUT:** `sase_bob.md` has no `sase_project` or alias; SASE project is `sase-bob` (hyphen!), so `sase-bob` walks up to `dev.md` → **`+dev`**! | Bryan should add `sase_project: sase-bob` (or `project_name_aliases: [sase-bob]`) to `sase_bob.md`! |
| `#+actstat`, `#+roost`, `#+snipstop`, `#+sase-spotify` | **Unknown note** (today) | Refused (fail-closed) | — | Add `project_name_aliases` on `dev.md` (or dedicated project notes) for any SASE project Bryan wants to target by `#+<name>` from Keep. |

**Key architectural proof:** `bob-cli` NEVER needs to query SASE or know `sase project list` (`decisions:task-owned-sase-blocks`, `sase-bob/README.md`). `src/native/parent_notes.rs` already returns `ResolvedParent { route, matched: ParentMatchKind::Stem | ParentMatchKind::Alias(String) }`. Prepending `+<alias>` strictly when `matched == Alias(alias)` (and the destination note's `sase_project:` frontmatter doesn't already equal `alias`, and the recipe body doesn't already start with a `+<project>` override) solves `#+tailnet` → `dev.md` + `+tailnet` using 100% pure vault metadata!

### 2. Fleet Topology & Sync Interaction (`decisions:servers-queue-note-writes`)

- **`athena`** runs 24/7 with `bob-vault-sync.service` (`inotifywait` + 15s poll), `bob-ref-intake.timer` (every 2m), `sase-bob` `bob_dispatch` (every 60s), and `approved_launch: true`. It is `agents.writer: athena` in `chezmoi/home/dot_config/bob/config.yml`.
- **`apollo`** runs 24/7 with `sase-bob` `bob_dispatch` and `approved_launch: true` for tasks carrying ```` ```sase @apollo ````.
- **`kellys_mbp`** runs `bob tick` (`*/5 * * * *`, `gkeep: manual`) and `com.bbugyi.bob-vault-sync.plist`, and sleeps when closed.
- **Direct writes & `notes.servers`:** `notes.servers: [athena, apollo]` is currently commented out in `config.yml`, and `decisions:servers-queue-note-writes` explicitly restricts the note queue to dispatch task-line mutations (`anchor`/`claim`/`refuse`) and reading-task insertion — leaving direct task writers (like `bob capture`, and here `bob gkeep sync`) to write directly under `bob_sync.lock` and rely on block-level merge (`decisions:sync-merges-task-blocks`). That is essential here: if Keep task creation queued for the Mac to apply, phone-to-agent dispatch would stall whenever the MacBook is asleep.
- **Latency budget (end-to-end):** Keep edit settle (`60s`) + `bob-gkeep-auto.timer` (`2m` cadence, avg `60s`) + `sase-bob` `settle_seconds` (`60s`) + tick (`≤60s`) = **~2.5 to 4 minutes** from closing a Keep note on Bryan's phone to agent launch (add ~15–20s for `bob-vault-sync` to `apollo`).

### 3. Existing Code Reusability in `bob-cli`

Almost every building block already exists in `bob-cli`:
- `src/native/parent_notes.rs`: strict area/project/alias resolution (`resolve_parent_in`, `ParentMatchKind::Stem | Alias`).
- `src/native/gmail/route.rs`: proven precedent for prefix-based label routing and `⚠️ <SOURCE> ROUTE:` inline warnings.
- `src/native/sase_opener.rs` & `src/native/task_block_layout/sase.rs`: canonical Zone 4 `sase` / `sase @<machine>` fence rendering (`render_sase_fence_lines`, dynamic backtick length, machine-only empty fences).
- `src/native/config/agents.rs` & `src/native/agents/ownership.rs`: `agents.writer` and `agents.machines` config loading and slug validation.
- `src/native/capture/plan.rs`: `format_task_line_with_status` (exact ordering of `#task`, `💡`, `#agent`, `[created_at::]`, `[created::]`, `^block_id`).
- `src/native/gkeep/imports.rs`: `TransactionFile` already tracks a per-file `destination` and per-entry `path`, and `.bob/gkeep/imports/*.json` is already allowlisted in vault `.gitignore`.
- `src/native/gkeep/status.rs` & `config.rs`: `read_token_unattended()`, single-flight locks, 60s contact floor, exponential 429/offline/error backoff (`60m → 6h` on `rate_limited`).
- `src/native/agent_tags.rs` (`refuse_agent_requests` in `src/native/gkeep/pull.rs`): blocks LLM agents (`SASE_AGENT_NAME` / `AI_AGENT`) from creating `#agent` or `sase` blocks via `bob gkeep`, while allowing human and host-service (`systemd`) runs cleanly.

---

## Detailed Recommended Design

### 1. Classification & Routing Decision Flow

**Caption:** Shared, pinned, and invalid notes never auto-dispatch; exact `stamped_fp` matches clear via archive-only on manual `bob gkeep pull`, while valid `#sase` + `#+<project>` notes auto-pull on `athena` and standalone `#+<project>` notes route on manual pull.

```mermaid
---
title: "How should bob gkeep classify a Keep note?"
accTitle: "Keep note classification and routing decision tree"
accDescr: "Four decisions route a Keep note to clear-only archive, skip or hold, auto-pull into a project note as an armed agent task, manual pull into a project note, or ordinary inbox pull."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 180
---
flowchart TD
  Q0{{"`**Matches stamped_fp?**`"}}
  Q1{{"`**Shared or pinned?**`"}}
  Q2{{"`**#sase + #+project?**`"}}
  Q3{{"`**#+project only?**`"}}

  CLEAR["`**Clear on pull**<br/>Archive only`"]
  SKIP["`**Skip auto**<br/>Unarmed on pull`"]
  AUTO["`**Auto-pull**<br/>#agent task`"]
  ROUTE["`**Manual pull**<br/>To project note`"]
  INBOX["`**Manual pull**<br/>Inbox or URL clip`"]

  Q0 -->|Exact| CLEAR
  Q0 -->|No| Q1
  Q1 -->|Yes| SKIP
  Q1 -->|No| Q2
  Q2 -->|Valid| AUTO
  Q2 -->|No| Q3
  Q3 -->|Yes| ROUTE
  Q3 -->|No| INBOX

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3

  class Q0,Q1,Q2,Q3 decision
  class CLEAR,AUTO,ROUTE,INBOX outcome
  class CLEAR proposed
  class AUTO proposed
  class ROUTE proposed
  class SKIP risk
```

*(Rendered with `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config: `759.4 × 958 px`, fit `86.0%`, visually verified.)*

### 2. Label Grammar & Recipe Extraction Rules

#### Control Labels (read from `note.labels`, ASCII case-insensitive)

- **`sase`** (exact; optional leading `#` tolerated defensively): enables SASE auto-pull and `#agent` arming **iff** paired with one valid `+<project>` label.
- **`+<name>`** (starts with `+`, non-empty, no whitespace): project route label. At most **one** per note. Resolved via `parent_notes::resolve_parent(bob_dir, name)`.
- **`@<machine>`** (starts with `@`, valid `sase_opener::machine_slug`): optional target Agent Machine. At most **one** per note. Validated against `agents.machines` (when configured) and `agents.writer` (`athena`). Ignored with a warning when `sase` is absent.
- **Control labels are consumed:** `sase`, resolved `+<project>`, and resolved `@<machine>` (when `sase` is active) are omitted from the task's `- 🏷 ...` child bullet; all other Keep labels remain.
- **No accidental prose triggers:** Text containing `#sase` or `#+bob` *without* the matching Keep label in `note.labels` is plain prose (critical so notes *about* `#sase` — like `bob-cli-15g` itself! — never auto-launch). `bob gkeep list` may show a subtle dim hint if inline `#+...` text lacks its Keep label.

#### Text Splitting & SASE Block Assembly

1. **Standalone `#+<project>` (no `sase` label):**
   - Never creates `#agent` or a `sase` block.
   - Strips token-bounded inline `#+<project>` from `content.text` (and `content.title` if present), collapsing extra spaces and dropping lines that become empty.
   - If the remaining note is an eligible R5 URL-only note, `#+<project>` supplies its reference clip parent (explicit inline `@route` still wins if identical, or warns on conflict). Otherwise, renders as an ordinary unarmed task in `<project>.md` on `bob gkeep pull`.
2. **`#sase` + `#+<project>` (+ optional `#@<machine>`):**
   - **Priority over R5 URL clipping:** Explicit `#sase` always creates a `#agent` task, never a reading-queue PDF clip (so a Keep note with a GitHub/blog URL + `#sase #+bob #research_swarm` launches an agent instead of clipping a PDF!).
   - **Split on inline `#+<project>`:** Find the first token-bounded inline `#+<project>` in `content.text`.
     - If found: everything **before** it is `prose_raw`; everything **after** it is `recipe_raw`.
     - If not found (labels added via Keep's label picker): all of `content.text` is `prose_raw` and `recipe_raw` is empty.
   - **Strip attached control tokens from both halves:** Remove token-bounded occurrences of `#sase`, `#+<project>`, and `#@<machine>` (only for labels actually present in `note.labels`) from both `prose_raw` (and `content.title`) and `recipe_raw`. This allows `#@<machine>`, `#+<project>`, and `#sase` in **any** order without leaking `#sase` or `#@apollo` into the SASE block.
   - **Preserve recipe formatting:** Trim only leading/trailing blank lines and the single separating space/newline immediately after the directive cluster; preserve internal newlines, blank lines, and relative indentation verbatim for multi-line recipes.
   - **Prepend `+<alias>` only when necessary:** If `resolved_parent.matched` is `ParentMatchKind::Alias(alias)` AND the destination note's `sase_project:` frontmatter does not already equal `alias` AND `recipe` does not already begin with a `+<word>` project override, prepend `+{alias}` (`+{alias} {recipe}` for single-line, `+{alias}\n{recipe}` for multi-line, or `+{alias}` if empty).
   - **Non-empty task title guard:** Derive task title from cleaned `content.title`, else first non-blank line of `prose_raw`, else first checklist item, else image fallback when attachments exist. If still empty (e.g., an untitled note starting immediately with `#sase #+bob #plan ...`), **hold** the note with diagnostic `missing_task_title` rather than emitting an `"Untitled"` `#agent` task.
   - **Canonical task block output (Zone 4 SASE block before Zone 6 authored children, per `decisions:task-owned-sase-blocks` and `decisions:task-lines-carry-birth-and-close-minutes`):**

```markdown
- [ ] #task Check Tailscale DNS flake [💡](https://keep.google.com/u/0/#NOTE/example "Open in Google Keep") #agent [created_at:: 2026-12-23T19:50] [created::2026-12-23] ^check-tailscale-dns
	```sase @apollo
	+tailnet #plan
	Compare DNS latency before and after the last upgrade.
	```
	- Reproducible on apollo after suspend
	- ![[img/20261223_195012_keep.jpg|400]]
```

   - **Machine opener rule:** Omit `@<machine>` when no `#@<machine>` label was given (so `agents.writer` — `athena` — owns it by default; empty recipe omits the fence completely). When `#@apollo` (or explicit `#@athena`) is given, emit ```` ```sase @apollo ```` via `task_block_layout::sase::render_sase_fence_lines`, keeping an empty machine-only fence when the recipe body is empty (already natively supported by `bob-cli` and `sase-bob`).
   - **Mint `^block-id` at creation:** Minting the block ID on pull avoids an extra `bob agents anchor` rewrite and gives Pass 2 a permanent handle to the task even after edits or moves (`Ctrl+Shift+M`).

### 3. End-to-End Lifecycle & State Machine

**Caption:** Every `#sase` Keep note moves deterministically from settled draft → pulled `#agent` task → content-guarded Keep stamp → clear-only archive on manual `bob gkeep pull`, while any mid-flight or post-stamp edit cleanly diverts to `Revised` without data loss.

```mermaid
---
title: "What lifecycle states does a Keep #sase note pass through?"
accTitle: "State machine for a Google Keep #sase note"
accDescr: "State diagram showing a Keep note moving from drafted through settling, pulled into the vault, stamped in Keep once launched, waiting, or refused, and finally archived by manual pull or marked revised if edited."
---
stateDiagram-v2
  state "In Keep (unstamped)" as DRAFT
  state "Pulled to project.md" as PULLED
  state "Stamped in Keep" as STAMPED
  state "Revised (edited)" as REVISED
  state "Archived in Keep" as ARCHIVED

  DRAFT --> PULLED : settled >= 60s (sync)
  PULLED --> STAMPED : launched / waiting / refused
  PULLED --> REVISED : edited before stamp
  STAMPED --> ARCHIVED : bob gkeep pull (exact stamped_fp)
  STAMPED --> REVISED : edited after stamp
  REVISED --> ARCHIVED : manual pull imports revision
```

*(Rendered with `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config: `560.1 × 854 px`, fit `100.0%`, visually verified.)*

#### Step-by-Step Handoff Across Hosts

| Stage | Host / Component | Action & Safety Invariant |
| --- | --- | --- |
| **1. Capture** | Phone / Google Keep | Bryan writes note, attaches `#sase`, `#+<project>`, optional `#@<machine>`, and any photos. Works offline. |
| **2. Sync Poll (Pass 1 — Intake)** | `athena` · `bob gkeep sync` (`bob-gkeep-auto.timer`, every 2–3m) | Uses `read_token_unattended()`, single-flight lock, and 429/offline backoff. Selects non-archived, non-pinned, non-shared `#sase` + valid `#+<project>` + valid optional `#@<machine>` notes with `now - note.edited >= 60s` and no prior receipt. Downloads pictures (holding notes with `_PENDING_UPLOADS` or retryable errors). Under `bob_sync.lock`, appends task(s) grouped per destination file (`<project>.md`), verifies parse + multiplicity, writes `.bob/gkeep/imports/<tx>.json` with `auto_sase: true`, `block_id`, `stamp_state: "pending"`, commits all touched targets + images + receipts in one scoped Git commit. **Leaves note in Keep.** |
| **3. Dispatch** | `athena` or `apollo` · `sase-bob` (`bob_dispatch`, unchanged) | Sees `#agent` task via `bob agents requests` (after `bob-vault-sync` for `apollo`). Validates `sase` block, exposure, and `private_sources`; drafts bead; binds `[[agents/YYYY/<bead>\|🤖 <bead>]]` (`agents/YYYY/<bead>.md`); launches agent and records `launched_at` (or writes `⚠️ AGENT:` refusal row / `needs_you` gate). |
| **4. Sync Poll (Pass 2 — Stamp)** | `athena` · `bob gkeep sync` | Scans vault receipts where `stamp_state` is `"pending"` or `"waiting"`. Looks up the task by `block_id` and its linked `agents/<YYYY>/<stem>.md` note (works for both `athena` and `apollo` once synced!). When `launched_at` is set (or `needs_you` launch gate, or `⚠️ AGENT:` refusal row), calls content-guarded **`op_stamp`** in `gkeep_adapter.py` (`expect == original_content` or `waiting_content`). Adapter syncs twice, re-reads post-sync `content_of(fresh)`, and returns it. Rust computes `stamped_fp` from that exact server-confirmed content, updates the receipt (`stamp_state: "launched" | "waiting" | "refused"`, `stamped_fp`, `stamped_agent`, `stamped_at`), and commits the receipt. If the note was edited in Keep before stamping (`status == "changed"`), refuses to overwrite and marks `stamp_state: "user_edited"`. |
| **5. Cleanup** | Any host (e.g., `kellys_mbp`) · manual `bob gkeep pull` | Scans vault receipts (synced via Git!). For any Keep note matching `stamped_fp` (with `stamp_state` in `"launched"` / `"refused"`): writes **zero** tasks, archives the note in Keep via content-guarded `op_archive`, and prints a dedicated **`Cleared from Keep (already launched — not re-imported)`** section. For notes still `pending` / `waiting`: leaves them in Keep (`⏳ awaiting agent launch`). For notes edited after stamp (`fp != stamped_fp`): classifies as **`revised`** so Bryan's edits are imported and never silently discarded. |

### 4. Stamp Format (Visual Craft in Google Keep)

Keep the stamp quiet, scannable, and faithful to Bob's existing `🤖 <agent>` and `YYYY-MM-DD HH:MM` conventions (`decisions:task-log-entries-are-stamped-at-write`, `docs/agents.md`):

- **Plain `Note` — launched on default machine (`athena`):**
  ```text
  Fix Keep image rendering
  #sase #+bob #plan

  🤖 bob-cli-42 · 2026-12-23 19:56
  ```
- **Plain `Note` — launched on non-default machine (`apollo`):**
  ```text
  🤖 bob-cli-42 on apollo · 2026-12-23 19:56
  ```
- **Plain `Note` — waiting on Launch gate (`needs_you`, e.g., `$(...)`):**
  ```text
  ⏳ bob-cli-42 · awaiting launch · 2026-12-23 19:55
  ```
  *(Automatically updated in place — guarded against `waiting_fp` — to `🤖 bob-cli-42 · 2026-12-23 19:57` once launched.)*
- **Plain `Note` — refused by `sase-bob` (`⚠️ AGENT:` row):**
  ```text
  ⚠️ Not launched (bob.md) · <short reason> · 2026-12-23 19:56
  ```
- **Checklist `List` (no writable `.text` field in `gkeepapi`):**
  Appends ` · 🤖 bob-cli-42 (19:56)` to `note.title` (or sets `note.title` if empty).
- **Never create per-bead Keep labels:** Google Keep has a low global label cap (~50–100) and displays every label in the sidebar and `#` autocomplete menu; per-bead labels would permanently pollute the account.

### 5. CLI Surface & Terminal Output (`cli_rules.md` Compliant)

Add one new subcommand under `bob gkeep` (alphabetical: `doctor`, `list`, `login`, `migrate-markers`, `migrate-tasks`, `pull`, `status`, **`sync`**):

```bash
bob gkeep sync [-b|--bob-dir DIR] [-C|--no-commit] [-d|--dry-run] [-f|--format human|json] [-q|--quiet]
```

- Follows the exact `bob gmail sync` / `bob gcal sync` convention: writer-pinned, unattended, non-prompting (`read_token_unattended()`), single-flight locked (shares `pull.lock` so manual `pull` and `sync` never race), and backoff-gated.
- Exits `0` on `ok`, `quiet` (nothing due), and transient backoff waits (`offline`, `rate_limited`, `busy`) so `systemd` timers don't generate false crash noise; escalates after sustained stall or `auth`/`locked` failure (just like `bob tick`!), optionally firing a `sase notify` alert on `athena` if auth expires or token stays locked.
- `bob gkeep sync -d` previews both notes it would auto-pull (with exact target note, `#agent`, and `sase` fence Markdown) AND notes it would stamp!

#### Clear, Beautiful `bob gkeep pull` Output (Directly Addressing 19:54)

```text
Google Keep pull · 2 to import · 1 launched to clear

Imported
  ✓ Buy groceries                  → gkeep_inbox.md · archived
  ✓ Clean up old test fixtures     → bob.md (via #+bob) · archived

Cleared from Keep (already launched — not re-imported)
  ⊘ Fix Keep images                already in bob.md as 🤖 bob-cli-42 (19:56) · archived in Keep

Held in Keep
  ⏳ Tune apollo cache             already in bob.md · waiting for agent stamp · stays in Keep

✓ 2 imported (1 → gkeep_inbox.md, 1 → bob.md) · 1 launched note archived (not re-imported) · 1 awaiting stamp
```

- `bob gkeep pull -d` renders a matching **`Would clear from Keep (already launched — no task written)`** block apart from the Markdown preview.
- `bob gkeep list` adds a `TARGET` column (showing `→ bob`, `→ dev (+tailnet)`, `bob @apollo`) and clear color-coded states (`launched`, `dispatching`, `settling`, `hold`).
- `bob gkeep doctor` gains a `sync` check: validates `gkeep.sync.writer`, unattended token readability (`read_token_unattended()`), `agents.writer` / `agents.machines`, and `bob-gkeep-auto.timer` readiness.

### 6. Configuration & Chezmoi Rollout

#### `~/.config/bob/config.yml` (`chezmoi/home/dot_config/bob/config.yml`)

Reuse existing `agents.writer: athena` and `agents.machines: [athena, apollo]`. Add an optional, inert-by-default `gkeep.sync:` block:

```yaml
gkeep:
  email: bryanbugyi34@gmail.com
  # Per-host unattended token: e.g. on athena a mode-0600 file (matching telegram_bot_token)
  # or on macOS Keychain (`security find-generic-password ...`), via chezmoi template.
  sync:
    enabled: true        # default false (inert until opted in)
    writer: athena       # single host allowed to auto-pull and stamp Keep
    settle_secs: 60      # minimum quiet time since note.edited before auto-pull
    interval: 2m         # minimum cadence / backoff floor (2m–1h)
    stamp: true          # stamp Keep notes once launched/waiting/refused (false = archive immediately)
```

*(Notice `gkeep.sync.stamp: true|false`! That single boolean makes Option A the default AND lets Bryan flip to Option B's immediate-archive behavior with a one-line config change if he ever prefers Keep Home to drain immediately!)*

#### Scheduler on `athena` (`chezmoi/home/dot_config/systemd/user/`)

Mirror `bob-ref-intake.service` and `bob-ref-intake.timer` exactly:
- `bob-gkeep-auto.service` (`Type=oneshot`, `Nice=10`, `ExecStart=/home/bryan/.cargo/bin/bob gkeep sync -q`)
- `bob-gkeep-auto.timer` (`OnBootSec=2min`, `OnUnitActiveSec=2min`, `RandomizedDelaySec=15s`, `Persistent=true`)

#### Safe Rollout Sequence

1. **Upgrade `bob` on both `athena` and `kellys_mbp` first** (via `bob-cli`'s daily release train, `decisions:bob-cli-releases-ride-a-daily-train`) so Mac `bob gkeep pull` understands `stamped_fp` receipts before `athena` writes any.
2. **Add missing vault aliases** where desired (e.g., `sase_project: sase-bob` / `project_name_aliases: [sase-bob]` on `sase_bob.md`, plus any SASE projects under `dev.md` Bryan wants to address with `#+<project>`).
3. **Configure unattended Keep token on `athena`** (mode `0600` file, verified with `bob gkeep doctor` on `athena` so `gpg-agent` lockouts can never stall background sync).
4. **Enable `gkeep.sync.enabled: true` + `bob-gkeep-auto.timer` on `athena`**, test with one `bob gkeep sync -d`, then one live `#sase #+bob` test note, verify stamp in Keep, and verify clear-only output on `bob gkeep pull` from the MacBook.

---

## Multi-File Transaction & Protocol Implementation Summary

To keep implementation clean and low-risk across `bob-cli` and `chezmoi`:

1. **`bob-cli` — Label Parser & Planner (`src/native/gkeep/labels.rs`, `plan.rs`):**
   - Pure parser classifying `note.labels` + `note.content` into `KeepRouting` (`Inbox` | `ProjectRoute` | `SaseDispatch` | `RouteProblem`) and `SplitContent` (prose, recipe, machine, alias prepend).
   - Planner checks `stamped_fp` / `auto_sase` receipts first (separating `Launched` clear-only, `Dispatching` awaiting stamp, `Settling`, `Hold`, and `Revised`).
2. **`bob-cli` — Multi-Destination Transactions & Additive Receipts (`src/native/gkeep/imports.rs`, `pull.rs`, `render.rs`):**
   - Group task writes by destination file (`gkeep_inbox.md`, `bob.md`, `dev.md`, ...), creating one v1 `TransactionFile` per destination file, settling/verifying each file under `bob_sync.lock`, and committing all destinations + receipts + `img/` copies together in one scoped Git commit.
   - Extend `ImportEntry` with optional `#[serde(default, skip_serializing_if = "Option::is_none")]` fields (`auto_sase`, `block_id`, `stamp_state`, `stamped_fp`, `stamped_agent`, `stamped_at`). Zero `.gitignore` changes needed!
   - Render `#sase` tasks with `capture::format_task_line_with_status` (`#agent` + minted `^block_id`) and Zone 4 `task_block_layout::sase::render_sase_fence_lines`.
3. **`bob-cli` — Guarded Adapter `op_stamp` (`scripts/gkeep_adapter.py`, `src/native/gkeep/adapter.rs`, `model.rs`):**
   - Add protocol-v1 `"stamp"` op using the exact `decide_archive` content-and-attachment guard, updating `note.text` (for `Note`) or `note.title` (for `List`), double-syncing, and returning server-confirmed post-sync `content` so Rust hashes `stamped_fp` from live server bytes.
   - Add unit tests in `--self-test` (`just check-adapter`) covering `Note`, `List`, `changed`, `missing`, and `already_archived`.
4. **`bob-cli` — `bob gkeep sync`, `list`, `pull`, `status`, `doctor` (`src/native/gkeep/sync.rs`, `cli.rs`, `list.rs`, `pull.rs`, `status.rs`, `indicator.rs`, `doctor.rs`):**
   - Implement two-pass `bob gkeep sync` (intake + vault-observed stamp pass) reusing `status.rs`'s unattended token + backoff gate machinery.
   - Update `list`, `pull` (including dry-run and JSON), `status`/`indicator` (excluding cleanly stamped `launched` notes from urgent `pull.total`), and `doctor`.
   - Keep `sase-bob` completely untouched.
5. **`chezmoi`:**
   - Update `home/dot_config/bob/config.yml` (or `.tmpl` for host-specific unattended `token_command`) with `gkeep.sync:` (`writer: athena`).
   - Add `home/dot_config/systemd/user/bob-gkeep-auto.{service,timer}` on `athena`.

---

## Recommended Phasing for the Implementation Plan

| Phase | Scope | Value Delivered |
| --- | --- | --- |
| **Phase 1: Label Routing & Multi-File Pull** | `labels.rs` (`#+<project>` standalone + `#sase` parsing, `parent_notes` alias rule), multi-destination transactions in `pull.rs`/`imports.rs`, `bob gkeep list` `TARGET` column, `bob gkeep pull` support for `#+<project>` and `#sase` tasks. | Immediate standalone `#+<project>` routing win + testable `#sase` task rendering before any background daemon or Keep mutation exists. |
| **Phase 2: Unattended `bob gkeep sync` & Guarded Keep Stamping** | `op_stamp` in `gkeep_adapter.py`, additive receipt stamp fields (`block_id`, `stamped_fp`, `stamp_state`), `bob gkeep sync` (Pass 1 intake + Pass 2 vault-observed stamp + backoff + settle window), clear-only `bob gkeep pull` output, `status`/`indicator`/`doctor` updates. | Full hands-free phone-to-agent dispatch + in-Keep agent stamps + unmistakable clear-only cleanup. |
| **Phase 3: Fleet Deployment (`chezmoi` + Vault Aliases)** | Unattended Keep token setup on `athena`, `gkeep.sync:` config in `chezmoi`, `bob-gkeep-auto.{service,timer}` on `athena`, vault `sase_project` / `project_name_aliases` touch-ups (e.g. `sase_bob.md`). | Live 24/7 end-to-end operation across `athena`, `apollo`, and `kellys_mbp`. |

## Governing Decisions Referenced

- `decisions:task-owned-sase-blocks` — Zone 4 bare `sase` fence placement, opaque payload handling (`bob-cli` never parses SASE macros), signed-agent write protection.
- `decisions:machine-owns-agent-request` — `sase @<machine>` opener, `agents.writer` default (`athena`), `agents.machines` list (`athena`, `apollo`), single-owner dispatch writes.
- `decisions:servers-queue-note-writes` & `decisions:sync-merges-task-blocks` — Server task-creation writes stay direct under `bob_sync.lock` and rely on block-level merge, while dispatch claim/anchor/refuse writes follow the note queue when enabled.
- `decisions:capture-edits-sase-blocks` & `decisions:capture-percent-o-tags-tasks` — `#agent` tag placement and explicit machine-only fences.
- `decisions:task-lines-carry-birth-and-close-minutes` & `decisions:task-log-entries-are-stamped-at-write` — Keep creation instant as authoritative birth minute and `YYYY-MM-DD HH:MM` timestamp style.
- `decisions:task-todos-ask-but-never-block` — Unfinished `TODO:` markers in Keep notes surface to workers without blocking dispatch.
- `decisions:agent-walk-counts-waiting-tasks` — Keep-originated tasks join the standard `]a` Agent Walk and Obsidian Agent Card lifecycle unchanged.
- `decisions:bob-cli-releases-ride-a-daily-train` — Upgrade ordering across `athena` and `kellys_mbp` before enabling `stamped_fp` receipts.
