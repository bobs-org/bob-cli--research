# Agent names in record note leads — consolidated research

> **Research query:** How should the `^agent-names-in-record-notes` task in `~/bob/bob.md`
> be designed and implemented so the feature is intuitive, reliable, and beautiful? Is
> the plan a good idea, would a different approach be better, which requirement
> adjustments are justified (called out clearly), and what is the recommended solution?

![Infographic: Who wrote this note? Agent names in record note leads. The recommended design keeps authorship in the italic lead (human notes unchanged; agent notes add a robot mark and the full agent name); it is worth building because 287 dated notes in one album cluster, about 85% of them, in batch-write minutes that host-level git sync cannot attribute; the agent.name_env config selects the name (first nonblank value wins, an invalid name warns and writes unsigned, the list ships empty); history is preserved (new top-level dated notes only, canonical input verbatim, tidy never signs, no backfill, filing attribution rather than authentication); and the feature is enabled last, after the plugin and Mac readers and then Bob's grammar and writer are updated.](record_note_agent_leads_infographic.png)

## Bottom line

**Verdict: BUILD.** All four researchers independently said build, and my verification
supports them. The problem is real and already large: the `sase_blog_zettel` album
holds 287 dated notes of which ~85% landed in a dozen write minutes that each hold five
or more notes (73 notes at `2026-12-07 12:57`, 71 at `2026-12-08 19:17`) — unmistakably
agent batch passes, indistinguishable from Bryan's own lines except by reading the
prose. Git cannot answer "who wrote this": record-note writes reach git only through
batched per-host `vault(apollo): …` sync commits. The line itself has to carry
authorship, and stamping it at write time is the same move that made dates reliable
(`decisions:task-log-entries-are-stamped-at-write`).

**Recommended shape** (full spec in [Recommended solution](#recommended-solution)):

```markdown
- *2026-12-11 09:10* — Mention bead triage!
- *2026-12-11 11:22 · 🤖 research.91.grk* — Folds into Plan Mode is a Gate.
```

The agent name joins the write minute
**[inside the existing italic lead](#why-in-the-lead-beats-after-the-dash)**, separated
by ` · ` — the interior the vault already uses for Schedule Log leads
(`*STAMP · TRANSITION* — body`, `split_schedule_log_lead` in
`src/native/task_log_stamp.rs:71`). Detection is
[Bryan's own idea, tightened](#requirement-adjustments): an ordered list of
environment-variable **names** in Bob's host config whose first non-blank **value** is
the agent name. Bob ships the list empty (feature off, zero SASE coupling); Bryan's
chezmoi config turns it on with one line naming `SASE_AGENT_NAME`.

## Ground truth

Everything below verified this turn.

**The writer is one choke point.** `stamp_note_text` in
`src/native/records/note_stamp.rs:39` is called only from `render_note_bullet`
(`src/native/records/render.rs:252`), which receives
`note_stamp: record_type.dated_notes.then_some(stamp)` from the record planner for both
create (`src/native/records/plan.rs:299`) and update (`plan.rs:1291`). Capture record
items (`@album/…` create and update) route through the same
`RecordCreateRequest`/`RecordUpdateRequest` planners via
`src/native/capture/record_note.rs` (writes) and `src/native/capture_record.rs`
(previews). One clock read per gesture. Nested children and `- #Section` group children
are never stamped.

**The grammar is strict and byte-positional.** `classify_canonical`
(`note_stamp.rs:52`) strips `*`, takes exactly 16 bytes of stamp, validates it as a
task-log minute, then requires `*` + ` — ` + nonblank body. Consequence, confirmed by
cld with a dry run and by me in the source: **today's bob double-stamps any lead that
carries an interior** — `*2026-12-11 08:13 · 🤖 x* — body` falls through to "plain
text" and gets a second stamp. The reader grammar must therefore ship in the same
bob-cli change as the writer.

**Two external readers parse this lead** — this was the swarm's one hard factual
conflict. cld claimed no plugin parses record-note leads and no other repo needs to
change; cdx and grk cited specific parsers. **cdx and grk are right; cld is wrong.**
[The signed-lead compatibility diagram](#figure-signed-lead-compatibility) sets bob's
reader beside the two external ones, tracing what each does with a signed lead today
and keeps once its parser accepts the optional actor.

<div id="figure-signed-lead-compatibility">

```mermaid
---
title: "How do signed leads behave across readers?"
accTitle: "Signed lead compatibility, today and proposed"
accDescr: "Three parser extensions prevent Bob from adding a second timestamp, preserve neighbour dates and clean snippets in the Links cabinet, and restore muted leads with spoken actors in Mac previews. Dashed arrows mean proposed parser extensions."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 18
    wrappingWidth: 200
---
flowchart TD
  subgraph TODAY["Today: signed leads reach existing readers"]
    direction LR
    BOB_OLD["`**Bob**<br/>Adds second timestamp`"]
    LINKS_OLD["`**Links cabinet**<br/>Loses dates; exposes lead`"]
    MAC_OLD["`**Mac preview**<br/>Renders verbatim`"]
  end
  subgraph NEXT["Proposed: readers accept the optional actor"]
    direction LR
    BOB_NEW["`**Bob**<br/>Preserves completed note`"]
    LINKS_NEW["`**Links cabinet**<br/>Keeps dates; strips lead`"]
    MAC_NEW["`**Mac preview**<br/>Muted lead; actor read aloud`"]
  end
  BOB_OLD -.->|extend parser| BOB_NEW
  LINKS_OLD -.->|extend parser| LINKS_NEW
  MAC_OLD -.->|extend parser| MAC_NEW
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class BOB_OLD,LINKS_OLD,MAC_OLD risk
  class BOB_NEW,LINKS_NEW,MAC_NEW outcome
  class BOB_NEW,LINKS_NEW,MAC_NEW proposed
  style TODAY fill:none,stroke:#C0392B
  style NEXT fill:none,stroke:#2E7D4F
```

_Accepting signed leads preserves canonical notes, neighbour dates, clean snippets, and accessible Mac previews._

</div>

- bob-plugins `plugins/bob-ledger-tools/src/242ib-plugin-record-links-model.js:313`:
  `RECORD_LINK_INDEX_ITALIC_STAMP = /^\s*\*(\d{4}-\d{2}-\d{2})(?:[ T]\d{2}:\d{2}(?::\d{2})?)?\*\s*—\s*/`
  feeds `recordLinkIndexStampDate` (Links-cabinet neighbour dates) and
  `recordLinkIndexStripStampLead` (snippets). An interior actor breaks date extraction
  and leaves the lead in snippets on new agent notes.
- bob-mac-capture `Sources/CaptureCore/RecordNoteStampLead.swift`: positional split
  (`chars[1 + 16] == "*"`, then space + em dash + space) used for muted stamp styling
  and VoiceOver text in record-note previews. An interior actor makes the line render
  verbatim — a display-only degrade, no data loss.

Both repos are Bryan's, both have tests around these parsers, and the feature is
config-gated, so this is a solvable [rollout-ordering problem](#ship-order), not a
blocker.

**The environment supplies the name today.** This process has
`SASE_AGENT_NAME=research.91.final` (the per-run name), `SASE_AGENT=1` (a boolean —
useless as a name), `LC_SASE_AGENT=1`, and `AI_AGENT=claude-code_2-1-341_agent` (set by
Claude Code itself; the emerging cross-vendor convention cld documented — it names the
*tool*, not the run). `SASE_AGENT_ID` is **not set**, yet
`src/native/plugins/deploy.rs:192` reads exactly that variable in `current_agent()` —
an existing, silently-dead SASE coupling in bob. It is both the cautionary tale for
hardcoding and a reuse site for the new resolver ([filed as follow-up](#follow-ups)).

**The config key must not be `records:`.** `docs/records.md:15` and `:1139`: a
leftover `records:` key in host configuration is ignored; album notes own schemas. A
new top-level block is required (grk caught this trap; cdx's `record_notes:` proposal
is legal but confusingly close).

**Governing decisions** (from the audited roster read):
`task-log-entries-are-stamped-at-write` (stamp-at-write, one stamp per gesture, never
backfill — the template this feature extends), `mac-capture-is-a-thin-client` (bob owns
validity and bytes; the Mac renders), `capture-keystrokes-have-latency-budgets`
(resolution is a few env reads on an already-loaded config; the Mac GUI lane carries no
agent vars at all), `record-section-bullets-select-record-h2s` and
`record-plus-names-a-sibling` (section and `+stem` semantics must not change),
`bob-cli-releases-ride-a-daily-train` (no version/CHANGELOG edits; additive change, no
`!`), `task-block-anatomy` (marks are display-only; bytes never change for display).

## Where the swarm disagreed and the resolutions

| Question | cdx | cld | grk | mus | Resolution |
| --- | --- | --- | --- | --- | --- |
| Name placement | After the dash: `*STAMP* — ` `` `agent: name` `` ` · body` | In the lead, with 🤖 | In the lead, plain | In the lead, plain | **In the lead** (see [below](#why-in-the-lead-beats-after-the-dash)) |
| 🤖 glyph | No (code span instead) | Yes, fixed sentinel | No ("identity is a name") | No | **Yes, default** — taste call, flagged ([Q1](#open-questions)) |
| Config key | `record_notes.agent_name_env` | `agents.detect` ({env, label} list) | `actor.env` | `agents.env_vars` | **`agent.name_env`** — plain list of names; mapping block so keys can grow (Q2) |
| Built-in defaults | `BOB_AGENT_NAME` built in | None; `BOB_AGENT` override hardcoded | None | None | **None — empty default, feature off** |
| Override / escape hatch | first-listed var | `BOB_AGENT` truthy/falsy | `--actor` flag | none in v1 | **None in v1**: list order is the override; `env -u VAR bob …` is the disable |
| Invalid value | Refuse the write | Sign as `agent` + warn | Unattributed + warn | Unattributed + warn | **Unattributed + warn** (never lose a note; warning names the variable, never echoes the value); **no fall-through** to later vars (cdx's point: don't pick a different identity on garbage) |
| Sign pre-stamped canonical input | No (verbatim) | Yes (R4) | No | No | **No** — canonical-is-verbatim is the load-bearing idempotence rule; reattributing pasted history manufactures provenance. The threat model is cooperative agents, not adversaries |
| Tidy's date-colon restamp | n/a (no backfill) | Never signs | May attach current actor | Never adds | **Never adds an actor** — tidy normalizes text someone else authored; it preserves an existing valid actor interior verbatim |
| External repos affected | plugins yes, Mac "not inspected" | **"none"** — wrong | plugins + Mac, with file-level evidence | plugins only noted lightly | **bob-plugins and bob-mac-capture both change** (verified) |

### Why in-the-lead beats after-the-dash

cdx's placement was chosen to keep the two external parsers working unmodified, backed
by a real parser probe. But it puts the agent token in the *body*: snippets, body
searches, copied quotes, and the Mac preview all see `agent: name ·` as content unless
each is taught to strip it — so the "no parser changes" advantage evaporates (cdx
itself requires a snippet-stripper change), while the body pollution remains. The lead
placement keeps metadata and prose on opposite sides of the em dash — the reading hinge
every surface already respects — and reuses an idiom the vault already has. Three of
four researchers converged on it independently, and the compatibility cost is two
small, test-covered parser extensions in repos Bryan controls, neutralized entirely by
shipping the config switch last.

## Requirement adjustments

Explicitly called out.

1. **"When found" → "whose value is the name."** `SASE_AGENT=1` can only say *an*
   agent ran; it cannot say *which*. The configured variable's value is the actor
   string. Configure `SASE_AGENT_NAME`, never `SASE_AGENT`. (All four agreed.)
2. **"No coupling" taken all the way: default off.** Bob ships an empty list — no
   `SASE_*`, no `AI_AGENT`, no `BOB_*` agent variable in Rust. Without config, output
   is byte-identical to today. This also keeps agent-run test suites and CI honest
   (this very turn has `SASE_AGENT_NAME` set; a default-on build would restamp
   fixtures).
3. **"After the datetime somewhere" → inside the italic lead**, ` · ` separated, before
   the closing `*`. [Rationale above](#why-in-the-lead-beats-after-the-dash).
4. **v1 scope = first-level ordinary notes in `dated_notes: true` albums**, via
   `bob records new`, `bob records update -n`, and capture record create/update.
   Nested children, `- #Section` group children, undated albums, task Work Logs, and
   notebooks keep today's bytes. (cdx wanted undated surfaces covered too — a real gap,
   an agent writing to a section is invisible — but it means inventing attribution
   grammar for unstamped lines; [defer](#follow-ups), resolver is shared.)
5. **The label is a filing attribution, not authentication.** It means "this line was
   written through bob under this identity." Direct file edits bypass it; that residual
   gap is closed socially (follow-up memory note: agents write record notes only
   through bob), not by policing.
6. **No backfill, ever.** Existing bytes stay. Batch-minute heuristics would mislabel
   Bryan's own `00:00` backdates.
7. **No new CLI flags and no privileged env vars in v1** (rejects cld's `BOB_AGENT`
   and grk's `--actor`). List order already gives override semantics — Bryan can list
   a generic wrapper variable first in *config* — and `env -u SASE_AGENT_NAME bob …`
   disables for one command. Zero growth of `cli_rules.md` surface until a need shows.

## Recommended solution

### Stored grammar

```text
- *YYYY-MM-DD HH:MM* — body                      (human, unchanged)
- *YYYY-MM-DD HH:MM · 🤖 NAME* — body            (agent)
```

One italic span; the em dash stays the hinge. `·` is U+00B7 with single spaces, exactly
the Schedule Log interior. 🤖 is a **fixed glyph, not configurable**: it is the
one-glance scan rule (a line without 🤖 is Bryan's), it matches the vault's emoji-idiom
house style (🛠️/🥀/🗓️ log headers), it makes the signed form self-explaining without
knowing what `research.91.grk` is, and it doubles as an unambiguous parser sentinel.
grk's objection — collision with the `🤖 **Rec:**` *body* marker on zettel — is
confined to `#hide` lines, and that ad-hoc body marker exists only because no identity
mechanism did; it can be retired once the lead carries identity. (Flagged as
[Q1](#open-questions) since it is the one real taste call.)

### Configuration

New top-level block; host config, chezmoi-managed.

```yaml
# ~/.config/bob/config.yml — bob ships no entries; absent list = never sign.
agent:
  name_env:
    - SASE_AGENT_NAME   # per-run name, e.g. research.91.grk
    - AI_AGENT          # tool name fallback, e.g. claude-code_2-1-341_agent
```

- Ordered list of environment-variable names. Validated at load (nonempty identifier
  per `[A-Za-z_][A-Za-z0-9_]*`); a malformed block warns (`agent_config_invalid`) and
  never blocks a write. Unknown keys ignored, like `gcal:`/`gmail:` — cld verified
  today's bob 0.8.0 ignores an unknown top-level block, so rollout order between
  bob-cli and chezmoi is forgiving.
- The block is a mapping so later keys (other surfaces opting in, display options) are
  additive.

### Resolution

Once per invocation, beside the clock.

1. Walk `agent.name_env` in order; the **first variable that is set and non-blank
   after trim is the selected source** — no fall-through past it.
2. If its value passes the name grammar, that is the agent name.
3. If it fails, emit one warning naming the **variable only** (`agent_name_invalid:
   SASE_AGENT_NAME`), never the value, and write unattributed.
4. No variable set → human, today's exact output.

Read through `native::env` (`bob_env::var`) so thread-local `TestEnvGuard` overrides
work; resolve once per gesture and thread the `Option<AgentName>` through the request
structs — one gesture, one stamp, one signer. Previews (`--dry-run`,
`capture_record.rs`) and commits run the same renderer, so preview bytes equal commit
bytes for the same resolved inputs.

**Name grammar:** trim; then require full match of `[A-Za-z0-9][A-Za-z0-9._@+-]{0,63}`
with at least one ASCII letter. Covers `research.91.grk` and
`claude-code_2-1-341_agent`; rejects `1` (so a mistakenly-listed boolean var degrades
safely), whitespace, `*`, `·`, `—`, backticks, newlines, control characters, and
bidi/Unicode trickery — everything that could break the lead or Obsidian.

### Writer rules

Conformance vectors; write minute `2026-12-11 08:13`, signer `research.91.grk`.

| Input text | Human run | Agent run |
| --- | --- | --- |
| `Spicy tuna` | `*2026-12-11 08:13* — Spicy tuna` | `*2026-12-11 08:13 · 🤖 research.91.grk* — Spicy tuna` |
| `2025-07-03: Lunch` (backdate) | `*2025-07-03 00:00* — Lunch` | `*2025-07-03 00:00 · 🤖 research.91.grk* — Lunch` |
| `*2025-07-03 18:30* — Dinner` (canonical) | verbatim | **verbatim** (no reattribution) |
| `*2025-07-03 18:30 · 🤖 x.y.z* — Dinner` (signed canonical) | verbatim | verbatim (idempotent; never double-sign) |
| Invalid lead (`*2025-02-30 18:30* — Typo`) | fresh stamp, text preserved | fresh stamp **+ signer**, text preserved |
| Nested child / `- #Section` child / undated album | unchanged | unchanged (v1 scope) |
| `records tidy` date-colon restamp | `*2025-07-03 00:00* — X` | identical — **tidy never signs** |

Date-colon input is a fresh write, so it carries the current signer with the chosen
historical date — attribution says who filed it, the date says when it happened. A
canonical lead (either form) is a completed note and stays verbatim: this preserves
today's idempotence and copy-between-records behavior, and refuses to manufacture
provenance on pasted history (majority position; cld's "sign canonical too" rejected —
see [Q4](#open-questions)).

### Reader changes

Each repo's grammar, strict writer / tolerant reader.

```text
canonical := "*" STAMP [ " · 🤖 " NAME ] "*" " — " BODY   ; BODY nonblank, NAME per grammar
```

- **bob-cli** `classify_canonical`: accept the optional interior; carry
  `signed: Option<String>` on `NoteLead::Canonical`. Switch from fixed byte offsets to
  string splits — 🤖 is 4 bytes and names are variable-length; add multibyte-adjacent
  tests. `restamp_dated_notes`/tidy inherit the change. Any other ` · …` interior stays
  non-canonical (today's fall-through), so the grammar does not loosen.
- **bob-plugins** (`242ib-plugin-record-links-model.js`): extend
  `RECORD_LINK_INDEX_ITALIC_STAMP` (and the strip used for snippets) with
  `(?: · 🤖 [name-alphabet]+)?` before the closing `*`. Dates keep extracting;
  snippets keep starting at the observation. Deploy via `bob plugins sync`.
- **bob-mac-capture** (`RecordNoteStampLead.swift`): accept the optional interior;
  return `(stamp, actor?, body)`. Render the actor as a second, slightly quieter run
  inside the muted lead; VoiceOver reads "stamp, actor, body" without asterisks.
  Positional constants become searches. House rules apply: compile before landing,
  `Scripts/macos-ci-check`, exact-SHA CI watch.

### Output

- JSON for `records new|update` and capture gains an **additive** optional
  `agent: {"name": …, "source": "<VAR>"} | null` plus the two warnings. Additive — no
  `!`, no grammar bump (this is vault format, not a capture token; capture grammar
  stays 48).
- Human output: one dim confirmation line when signed —
  `🤖 signed as research.91.grk (SASE_AGENT_NAME)` — so agents see their attribution
  and misconfiguration surfaces immediately.

### Beauty rules

- One italic run in source; Obsidian, GitHub, tracks, and PDF editions render it as a
  single muted lead with zero plugin help — authorship must survive plugins-off.
- No bold in the lead (zettel bodies already bold `**Rec:**`), no second emoji, no
  per-agent colors, no avatars, full name always (`grk` alone collides across swarms;
  the full name plus the minute finds the transcript via `sase chats`).
- Optional phase-2 polish only: Ledger Tools may paint the lead's actor as a quiet
  chip — display-only, bytes unchanged (`decisions:task-block-anatomy`). Not v1.
- Human notes render byte-for-byte as today; the eye pays only where an agent was.

### Ship order

The config-last gate makes cross-repo ordering forgiving, but readers-first is the
belt-and-braces order:

1. **bob-plugins + bob-mac-capture** (parallel): tolerant parsers, tests. Today's
   notes render identically.
2. **bob-cli**: config loader, resolver module (`agent_signature.rs` or similar),
   grammar + writer + tidy preservation, JSON field, docs, tests. Rides the daily
   train; still silent without config.
3. **chezmoi**: add the `agent.name_env` block (edit the chezmoi source via
   `sase repo open`, apply on apollo/athena/mac). Feature on. The next agent
   `bob records update -n` writes a signed lead.

### Docs, memory, tests

- Docs: `docs/records.md` ("Agent-signed notes" section + the kept-verbatim and tidy
  grammar amendments), `docs/reference/configuration.md` (`agent` block; note that
  listed variables' values are written into the vault), `docs/reference/json-outputs.md`
  (additive field + warnings), `docs/reference/vault-format.md` (lead grammar), Mac
  capture-previews and record-card/cabinet contract pages. Read `sase/memory/docs.md`
  and `sase/memory/cli_rules.md` before those edits.
- After acceptance, a new decision record (via `/sase_memory_write`), roughly
  "Agent record notes are signed in the italic lead at write": config-ordered env
  names, value is the name, default off, canonical verbatim, tidy never signs, no
  backfill; links `task-log-entries-are-stamped-at-write`. Glossary: new term plus a
  sentence on Record Note.
- Tests: [the writer-vector table above](#writer-rules) in `note_stamp.rs`; resolver
  units (order, first-set-wins, blank skip, invalid → warn + unattributed, no value
  echo, no fall-through past the selected source) under `TestEnvGuard`; CLI integration
  (signed dry-run bytes == write bytes with `BOB_NOW` fixed; unsigned run
  byte-identical to today; one capture batch → one signature across two records;
  `records tidy -a` over signed notes is a no-op); plugin fixture vectors for
  date-extraction and snippet-stripping on signed leads; Mac splitter tests for both
  forms plus a rejected interior containing `*`.

## Open questions

Each with a recommended default.

| # | Question | Recommended default |
| --- | --- | --- |
| Q1 | Include the fixed 🤖 in the lead, or name only (`*STAMP · research.91.grk*`)? | **Yes, include 🤖.** One-glance scannability, house emoji idiom, self-explaining. Pure taste call; dropping it changes only the sentinel string in all three parsers. |
| Q2 | Config spelling `agent.name_env`? | **Yes.** Any of the swarm's spellings works; this one says exactly what it is. Avoid anything starting `records` (ignored-key trap). |
| Q3 | List `AI_AGENT` as a second fallback so non-SASE agent runs (bare Claude Code/Codex) still sign? | **Yes.** Its value is a real, grammar-passing name; Bryan's interactive shells never carry it. |
| Q4 | Sign already-canonical pre-stamped input (cld's R4)? | **No.** Keep canonical-verbatim absolute; the dodge it closes is not in the threat model, and the idempotence/provenance costs are real. |
| Q5 | Additive `agent` JSON field in v1? | **Yes.** Cheap, additive, feeds tests and the Mac's accessibility text. |
| Q6 | New CLI flag or `BOB_AGENT` override var? | **Not in v1.** Config order + `env -u` cover the known cases; add a flag only when a concrete need appears. |

## Follow-ups

Not v1 — the plan should list them, not absorb them.

1. **Dead coupling bug:** `plugins/deploy.rs:192` reads `SASE_AGENT_ID`, which SASE
   never sets, so deploy provenance records nothing. Repoint `current_agent()` at the
   new resolver. (Filed as a `bug` task bead this turn.)
2. **Memory/skill note** instructing agents to write record notes only through
   `bob records update -n`/capture, never direct file edits — the residual attribution
   gap.
3. **Other surfaces later**, reusing the resolver: work logs, notebook bullets,
   undated albums and `- #Section` children (cdx's invisibility concern), each with its
   own format decision.
4. **Ledger Tools chip** polish, if the plain lead ever feels insufficient.

## Request and inputs

Lead researcher: `research.91.final`, 2026-12-11. Task:
`^agent-names-in-record-notes` in `~/bob/bob.md`.

> Make it so sase agent names get added (after the datetime somewhere) to record notes
> when agents add note bullets!
>
> - We should implement this in a generic way that does not couple bob with sase in any
>   way.
> - I was thinking one way we could achieve this is by specifying environment variables
>   in Bob's config that, when found, indicate that an agent is running the given
>   command.

This report consolidates four independent swarm reports — sibling files
`record_note_agent_leads__{cdx,cld,grk,mus}.md` — plus my own verification of every
load-bearing claim against bob-cli (workspace at `7c59e5dd`), bob-plugins and
bob-mac-capture (opened via `sase repo open`, both at `origin/master`), the live vault
task, this process's environment, and the decisions roster.

## Provenance

- Swarm reports: sibling `__cdx`, `__cld`, `__grk`, `__mus` files (read via
  `sase artifact read`). grk's figures (`actor_resolution`, `stamp_anatomy`,
  `ship_order`) moved alongside its report.
- bob-cli workspace at `7c59e5dd`: `src/native/records/{note_stamp,render,plan,notes_section}.rs`,
  `src/native/capture/record_note.rs`, `src/native/capture_record.rs`,
  `src/native/task_log_stamp.rs:63-74`, `src/native/plugins/deploy.rs:192`,
  `docs/records.md:15,550,1139`, `docs/reference/configuration.md`.
- bob-plugins (`sase repo open`, origin/master):
  `plugins/bob-ledger-tools/src/242ib-plugin-record-links-model.js:313-336`.
- bob-mac-capture (`sase repo open`, origin/master):
  `Sources/CaptureCore/RecordNoteStampLead.swift`, `RecordNoteStampLeadTests.swift`,
  `Sources/BobMacCapture/RecordNotePreviewView.swift`.
- Live environment of this turn (`SASE_AGENT_NAME`, `SASE_AGENT`, `AI_AGENT`,
  `SASE_AGENT_ID` unset); `~/bob/bob.md` task block and Work Log.
- Audited memory reads: decisions roster; `glossary:record note`, `glossary:note
  bullet`. Governing decisions cited inline.
- Vault corpus numbers (zettel 287/73/71) are grk's and cld's independent, agreeing
  counts; not re-counted here.
