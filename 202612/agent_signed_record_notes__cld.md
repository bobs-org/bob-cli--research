# Agent-signed record notes: who wrote this line?

Research for `bob#^agent-names-in-record-notes` (researcher `cld`, 2026-12-11).

> Make it so sase agent names get added (after the datetime somewhere) to record notes
> when agents add note bullets!
>
> - We should implement this in a generic way that does not couple bob with sase in
>   any way.
> - I was thinking one way we could achieve this is by specifying environment variables
>   in Bob's config that, when found, indicate that an agent is running the given
>   command.

## TL;DR

**Build it. Your env-var-in-config idea is the right mechanism.** I would add one
bob-owned override variable and tighten a few edges. Here is the result in a dated
album:

```markdown
## Notes

- *2026-12-03 17:38* — ![[img/20260616_140429.png|400]]
- *2026-12-08 19:16 · 🤖 zettel.4k.cld* — 📎 Fold → [[sase_blog_zettel/plan_mode_is_a_gate|Plan Mode is a Gate]] — …
- *2026-12-11 09:10* — Mention bead triage!
```

- **Where the name goes:** inside the italic lead, after the minute, joined by ` · `.
  The Schedule Log already uses this shape (`*STAMP · TRANSITION* — body`), so the vault
  has one consistent idea: *the italic lead holds facts about the line; the body holds
  what it says*.
- **🤖 marks every agent note.** A line without 🤖 is yours. The fixed 🤖 also serves
  as the parser's sentinel, so the grammar stays strict and cheap to read.
- **How bob finds out:** a new `agents.detect` list in `~/.config/bob/config.yml`
  names environment variables in priority order. The first one set wins, and its value
  is the name (`SASE_AGENT_NAME` → `research.91.cld`). bob's code never mentions SASE;
  only your chezmoi-managed config does.
- **One addition you didn't ask for:** a bob-owned `BOB_AGENT` variable that beats the
  list. Set it to a name to sign, or to `0`/`false`/`off` to force a human write. It
  gives you an escape hatch and gives tests and scripts a clean handle.
- **One reliability fix that has to ship with it:** today's bob *double-stamps* a
  signed lead that is passed back in. I checked this with a dry run (see
  [Evidence](#evidence-what-exists-today)), so the reader grammar must learn the signed
  form in the same change.

The full spec is in [Recommended solution](#recommended-solution).

## Evidence: what exists today

### How record notes get their stamp

- Albums with `dated_notes: true` give each first-level note bullet an italic lead:
  `- *YYYY-MM-DD HH:MM* — body` (`docs/records.md`, "Updating notes" and "Capture").
- The grammar lives in one small module, `src/native/records/note_stamp.rs`.
  `stamp_note_text(text, stamp)` applies three rules:
  - It keeps a canonical `*STAMP* — body` verbatim.
  - It rewrites a backdated `YYYY-MM-DD[ HH:MM]: body` to the italic lead.
  - It stamps anything else with the write minute.
- Its only writer call site is `render_note_bullet` in `src/native/records/render.rs`.
  `bob records new`, `bob records update -n`, and `bob capture @album/…` all reach it
  through `src/native/records/plan.rs`, using `capture/record_note.rs` for capture. So
  **one choke point covers every bob path that writes a record note.**
- Two things are never stamped: nested child bullets, and `- #Section` group notes,
  which `append_section_bullets` writes as plain `- child`.
- `bob records tidy` only restamps date-colon leads (`notes_section.rs`), and it
  "never invents a date".
- The stamp reuses the task-log minute (`task_log_stamp.rs`).
  `decisions:task-log-entries-are-stamped-at-write` already fixed the shape for a
  *suffixed* lead: a Schedule Log entry's italic lead is `STAMP · TRANSITION`, and its
  parser `split_schedule_log_lead` splits on `" · "`. Your vault already contains rows
  like `*2026-12-11 07:10 · 2026-12-11 → 2026-12-20* — 🎲 P1 → P2 decay`.

### How agents write record notes

- Agents call the CLI. 94 December chat transcripts mention `bob records update`, for
  example `bob records update sase_blog_zettel tree_shaker_not_a_jelly_maker -n "$TEXT"`.
  I found no transcript that edits a record file directly, but nothing prevents it, and
  no skill or memory note tells agents to go through bob. That gap is covered under
  [Risks](#risks-and-how-the-design-answers-them).
- bob commits nothing for these writes. They reach Git through the per-host
  `vault(apollo): …` sync commits, so **Git history cannot tell you who wrote a note**.
  The line itself has to carry that.

### The problem in numbers (`sase_blog_zettel`, today)

- The album has 287 dated notes. 245 of them (85%) fall in just 12 minutes that each
  hold five or more notes, such as `12:57` ×73 and `19:17` ×71. That pattern fits agent
  batch passes, though it is a heuristic, not proof.
- Only 73 notes carry a self-applied 🤖: the `🤖 **Rec: …** #hide` batch.
- The `19:16`/`19:17` batch looks just like your own notes (`*2026-12-08 19:16* — 📎
  Fold → … Per the accepted 2026-12-07 Rec (no comment from Bryan)`). Only the prose
  gives it away.
- The album's own summary says its records are *"in my own voice"*. This is the case
  where losing track of who wrote what costs the most.

### What the environment looks like inside an agent

From this agent's own process:

| Variable | Value here | Who sets it |
| --- | --- | --- |
| `SASE_AGENT_NAME` | `research.91.cld` | SASE |
| `SASE_AGENT` | `1` | SASE |
| `LC_SASE_AGENT` | `1` | SASE and your dotfiles. `LC_*` survives `ssh`, unlike the rest |
| `AI_AGENT` | `claude-code_2-1-341_agent` | Claude Code itself (cross-vendor convention, below) |
| `CLAUDECODE` | `1` | Claude Code |

Your dotfiles already detect agents this way.
`home/dot_config/sh/sase_agent_sudo_guard.sh` checks
`SASE_AGENT || LC_SASE_AGENT || CLAUDECODE`, and `agent_alias_guard.zsh` checks
`SASE_AGENT || CLAUDECODE`. So "an env var means an agent is running this" is already
how your setup works.

### Outside conventions

- **`AI_AGENT`** is the variable that tools are converging on to say "an AI agent is
  running this command".
  - [agents.md issue #136](https://github.com/agentsmd/agents.md/issues/136) is open.
    Its 2026-10 rewrite adopts `AI_AGENT` and demotes the older `AGENT` to a legacy
    fallback. It proposes values matching `^[A-Za-z0-9_-]{1,64}$`, with the agent slug
    first (e.g. `claude-code_2-1-284_agent`, the same shape as the value above). It also
    says consumers should treat `0`, `false`, `no`, or `off` as "not an agent".
  - Vercel's [`@vercel/detect-agent`](https://cdn.jsdelivr.net/npm/@vercel/detect-agent@1.2.3/README.md)
    pushes the same variable and suggests lowercase hyphenated names, with an optional
    `@version`.
  - Rust crates such as [`is-ai-agent`](https://docs.rs/crate/is-ai-agent/latest/source/README.md)
    check `AI_AGENT`/`AGENT` first, then vendor variables (`CLAUDECODE`, `GEMINI_CLI`,
    `CURSOR_AGENT`, …).
- **Commit attribution** has settled on a *named agent in a fixed slot*. The Linux
  kernel, LLVM, and Fedora use an `Assisted-by: <agent>/<model>` trailer
  ([summary](https://tessl.io/registry/skills/github/fluxcd/agent-skills/commit-assisted-by)).
  The lesson carries over: attribution belongs in a structured, predictable place, not
  in free prose.
- The [agenthint](https://pypi.org/project/agenthint/) detection spec advises printing
  *signal names, not variable values*, in diagnostics. That shaped the warning design
  below.

**Conclusion:** no standard variable gives a *per-run agent name*. `AI_AGENT` names the
*tool* (`claude-code`), not the run (`research.91.cld`). Only SASE knows the run name,
so a configurable variable list is required. Your instinct was right.

### Verified hazard: today's bob double-stamps a signed lead

Dry run against `sase_blog_zettel/out_of_tokens` (nothing written):

```text
-n "*2026-12-11 08:13 · 🤖 research.91.cld* — signed probe"
→ - *2026-12-11 11:22* — *2026-12-11 08:13 · 🤖 research.91.cld* — signed probe
-n "*2026-12-11 08:13* — canonical probe"
→ - *2026-12-11 08:13* — canonical probe
```

`classify_canonical` reads exactly 16 bytes of stamp and then expects `*`. Anything
inside the italics falls through to "plain text" and gets a second stamp. The new
grammar must reach every reader together with the writer. Today the only readers are
`classify_note_text` and tidy's `restamp_dated_notes`.

`bob-plugins` was checked by grepping every plugin's sources. No plugin parses
record-note leads; the lead is plain italic Markdown that Obsidian renders natively.
Mac Capture never parses grammar (`decisions:mac-capture-is-a-thin-client`) and never
runs with agent variables. **No other repo needs to change.**

## Is this a good idea?

**Yes, and it is overdue.** The reasons:

1. **Your notes and agent notes now share one surface.** Agents write most of the
   zettel album's notes in bulk. You curate an album "in my own voice", and you can't
   tell your voice from theirs without reading each line.
2. **Attribution is only reliable if bob writes it.** Today attribution is a prompt
   convention (`🤖 **Rec:**`), and one batch followed it while the next did not. Stamping
   at write time is what made dates reliable, and the same applies to authorship.
3. **The name leads somewhere.** `research.91.cld` plus the note's minute is enough to
   find the transcript (`sase chats`), the plan, and the bead behind a claim. A generic
   "AI wrote this" mark would lose that.
4. **It is cheap and stays in one place.** There is one writer choke point, one grammar
   module, no plugin or Mac work, and no cost on the capture keystroke path.

### What I would push back on or sharpen

- **"After the datetime somewhere" should mean *inside the italic lead*.** Putting it
  after the em dash, at the end of the line, or in a field reads worse and parses worse
  (comparison below).
- **"Generic, no coupling" should also mean "off unless configured."** bob should ship
  with no built-in agent variables: not `SASE_AGENT_NAME`, and not even `AI_AGENT`.
  Your chezmoi config switches it on. That gives literally zero coupling, and no
  surprise for any other bob user.
- **A config list alone has no escape hatch.** A shell that inherits an agent's
  environment would sign your own writes, and tests need a deterministic handle. A
  bob-owned `BOB_AGENT` (name, or `0` for "human") fixes both. bob already uses
  `BOB_NOW`, `BOB_DIR`, and `BOB_CONFIG_FILE` this way.
- **Don't backfill history.** Batch-minute heuristics would mislabel your own `00:00`
  backdates and short bursts. This follows the stamp decision's "legacy entries are
  never backfilled".
- **Don't treat the signature as review state.** The 🤖 records *who wrote the line*,
  not whether you agree with it. Endorsing or rejecting an agent note is a separate,
  later idea.

## Design options

### A. How bob learns it is running under an agent

| Option | Coupling | Reliability | Verdict |
| --- | --- | --- | --- |
| **A1. Config list of env vars** (your idea) | None in code; SASE appears only in your dotfiles | High: SASE sets the variable on every agent, and agents need do nothing | **Core mechanism** |
| A2. Only a bob-owned `BOB_AGENT` var | None | Medium: SASE (or a wrapper) must export it, which puts bob knowledge in SASE | Keep as the **override**, not the mechanism |
| A3. CLI flag (`--agent NAME`) on `records`/`capture` | None | Low: agents must remember it, and forgetting fails silently | Reject |
| A4. Infer from host or Git (apollo/athena = agent) | None | Wrong: you also write on those hosts, and commits are batched | Reject |
| A5. Built-in detection of `AI_AGENT`/`CLAUDECODE` | Vendor knowledge in code | Medium: gives a tool name, not a run name | Reject as default; allow via config |

**Pick A1 + A2-as-override.**

### B. Where the name goes in the line

| Rendering | Reads as | Parse | Verdict |
| --- | --- | --- | --- |
| **B1** `*2026-12-11 08:13 · 🤖 research.91.cld* — body` | One muted lead, then your words | Strict, like the Schedule Log | **Pick** |
| B2 `*2026-12-11 08:13* · 🤖 research.91.cld — body` | Two leads; the roman name competes with the body | New two-part lead | Noisier |
| B3 `*2026-12-11 08:13* — 🤖 research.91.cld: body` | Name read as the start of the body | Collides with authored `🤖 **Rec:**` prose | Reject |
| B4 `… — body [agent:: research.91.cld]` | Trailing field noise; fights `#hide` and `^id` at the end | Dataview-queryable | Reject |
| B5 `… — body #agent/research_91_cld` | Floods the tag pane; tags already mean things in records (`#hide`) | Lossy (dots) | Reject |

B1 keeps the body's left edge identical for human and agent notes. All the metadata
stays in one quiet italic run, and it matches a shape you already read every morning in
Schedule Logs. The 🤖 is the vault's existing idiom for agent output, so the mark needs
no explaining.

## Requirement adjustments (called out explicitly)

| # | Change | Why |
| --- | --- | --- |
| **R1** | **Add `BOB_AGENT`**, a bob-owned override that beats the config list. A name signs as that name, `1/true/yes/on` signs as `agent`, and `0/false/no/off` forces a human (unsigned) write. | Escape hatch for inherited environments, a test and script handle, and the same pattern as the other `BOB_*` variables. |
| **R2** | **Off by default.** Without an `agents:` block and `BOB_AGENT`, bob never signs. bob ships no list of known variables. | "Generic, no coupling", taken all the way. |
| **R3** | **🤖 is fixed, not configurable.** | It is both the visual cue and the parser's sentinel. A configurable mark would make the lead ambiguous with any other ` · ` suffix. |
| **R4** | **Sign pre-stamped input too.** When an agent passes `*2026-12-08 19:16* — …` (already canonical, today kept verbatim), bob inserts its signature. An already signed lead stays verbatim. | It closes the obvious dodge. The two kinds of error are not equal: a missing 🤖 lets agent text pass as your voice, while a stray 🤖 on a note an agent relayed is harmless. *Judgment call; see [Open questions](#open-questions-for-bryan).* |
| **R5** | **Only authored writes sign.** `records new`, `records update -n`, and capture sign; `records tidy` and every other maintenance rewrite never do, even when an agent runs them. | Tidy reshapes text someone else wrote. Signing it would misattribute. |
| **R6** | **v1 scope: first-level notes in dated albums.** Undated albums (only `podcasts` today), nested children, and `- #Section` group notes stay unsigned, as they are unstamped today. | The task says "after the datetime". Children inherit their parent's signature, and section notes would first need a dating decision. Build the resolver as a shared module so notebook and task notes can opt in later. |
| **R7** | **No backfill** of existing notes. | No reliable source of authorship exists, and this follows `decisions:task-log-entries-are-stamped-at-write`. |
| **R8** | **Follow-up outside bob-cli:** tell agents to write record notes only through `bob records update -n` / capture, and never by editing files. This goes in a SASE memory note or a small skill. | A signature only covers writes that go through bob. That is the one residual reliability gap. |

## Recommended solution

### 1. Configuration (`~/.config/bob/config.yml`)

```yaml
# Sign the record notes AI agents write through bob:
#   - *2026-12-11 08:13 · 🤖 research.91.cld* — Folds into Plan Mode is a Gate
# bob checks each variable in order. The first one that is set and not
# 0/false/no/off marks the run as an agent's, and its value is the agent's name.
# `label` replaces the value; a bare 1/true/yes/on reads as "agent".
# BOB_AGENT, when set, wins over this list. Unset: bob never signs.
# See "Agent-signed notes" in bob-cli docs/records.md.
agents:
  detect:
    - env: SASE_AGENT_NAME # research.91.cld
    - env: AI_AGENT # any other agent CLI (agents.md AI_AGENT proposal)
      label: agent
```

- **Shape:** `agents.detect` is an ordered list of `{env, label?}`. A mapping, not a
  bare list, so later keys (such as per-writer opt-ins) can be added without breaking
  it.
- **Validation at load:**
  - `env` must be a non-empty variable name.
  - `label`, when present, must pass the name grammar (§3).
  - Unknown keys are ignored, as in the `gcal`/`gmail` blocks. That also makes rollout
    order irrelevant. I verified that today's bob 0.8.0 ignores an `agents:` block: a
    dry run with it appended to a copy of your config planned normally with no
    warnings.
- **A malformed `agents:` block never blocks a write.** bob writes the note unsigned
  and adds the warning `agents_config_invalid`. A typo in this optional feature must
  not break your captures.
- **Where it lives:** your chezmoi source `home/dot_config/bob/config.yml`, so apollo,
  athena, and the Mac agree.

### 2. Resolution (once per process, like the clock)

Resolve the signer once per command run, next to `now`, and pass it down through the
request structs. One gesture gets one signature, the same rule as "one gesture, one
stamp".

1. **`BOB_AGENT`**, when set and non-blank:
   - a falsy value (`0/false/no/off`, any case) means **human**; stop and ignore the
     config;
   - a bare truthy value (`1/true/yes/on`) signs as `agent`;
   - any other value is the name.
2. Otherwise, walk **`agents.detect`** in order. The first entry whose variable is set,
   non-blank, and not falsy wins. Its name is `label` if set, else `agent` for a bare
   truthy value, else the variable's value.
3. Otherwise **human** (no signature).

Read variables through `native::env::var` so the existing thread-local
`TestEnvGuard` overrides apply in tests.

### 3. Name grammar

- A name is 1–64 characters from `[A-Za-z0-9._@+-]` and starts with a letter or digit.
  That covers `research.91.cld`, `claude-code_2-1-341_agent`, and `devin@1`.
- It excludes every character that could break the lead or Obsidian:
  - `*` (italics),
  - `·` and `—` (grammar),
  - `[ ] | # ^ $ \` ` < > %` and whitespace.
- **An invalid value still signs, as `agent`,** and adds a warning `agent_name_invalid`
  that names the *variable*, never its value (the agenthint advice). An agent note
  must never pass as yours just because its name was odd.

### 4. Writer rules (the conformance vectors)

Example values: write minute `2026-12-11 08:13`, signer `research.91.cld`.

| Note text passed in | Human run | Agent run |
| --- | --- | --- |
| `Spicy tuna` | `*2026-12-11 08:13* — Spicy tuna` | `*2026-12-11 08:13 · 🤖 research.91.cld* — Spicy tuna` |
| `2025-07-03: Lunch` | `*2025-07-03 00:00* — Lunch` | `*2025-07-03 00:00 · 🤖 research.91.cld* — Lunch` |
| `*2025-07-03 18:30* — Dinner` | verbatim | `*2025-07-03 18:30 · 🤖 research.91.cld* — Dinner` (R4) |
| `*2025-07-03 18:30 · 🤖 zettel.4.cdx* — Dinner` | verbatim | verbatim |
| nested child bullet | unchanged | unchanged |
| `- #Section` group notes | unchanged | unchanged (R6) |
| any note in an undated album | unchanged | unchanged (R6) |
| tidy restamp of `2025-07-03: X` | `*2025-07-03 00:00* — X` | same: tidy never signs (R5) |

**Idempotence:** passing in a signed line never changes it, and tidy over signed notes
changes nothing.

### 5. Reader grammar (ships in the same change)

```text
canonical := "*" STAMP [ " · 🤖 " NAME ] "*" " — " BODY      ; BODY non-blank
```

- Extend `NoteLead::Canonical` to carry `signed: Option<name>`.
- Update `classify_note_text`. Tidy's `restamp_dated_notes` then picks up the change
  for free.
- **Byte safety:** 🤖 is 4 bytes, and the current code slices fixed byte offsets
  (`rest.get(..16)`). Split on `"* — "` and `" · 🤖 "` with string searches, not
  offsets, and add a test with multibyte names nearby.
- **Strict writer, tolerant reader,** as with task logs. Readers accept exactly the
  plain and signed forms; any other ` · …` suffix stays non-canonical, which is
  today's behavior.

### 6. Output

- **JSON** for `records new|update` and `capture` gets an additive top-level `agent`
  field: `{"name": "research.91.cld", "source": "SASE_AGENT_NAME"}` or `null`.
  `warnings[]` gains `agent_name_invalid` and `agents_config_invalid`. This is additive,
  so it is not a contract break and needs no `!`.
- **Human output** adds one dim line when a write was signed:
  `🤖 signed as research.91.cld (SASE_AGENT_NAME)`. The agent sees the attribution, and
  a misconfiguration shows up immediately.
- **`--dry-run`** shows the signed bytes exactly, because it runs the same renderer.

### 7. Code map (bob-cli)

| File | Change |
| --- | --- |
| `src/native/config/agents.rs` (new) | `AgentsConfig { detect: Vec<AgentDetector { env, label }> }`, `load_agents_config()` |
| `src/native/agent_signature.rs` (new, shared) | `AgentSignature { name, source }`; `resolve_agent_signature(&AgentsConfig) -> (Option<AgentSignature>, Vec<Warning>)`; falsy and truthy tables; name grammar |
| `src/native/records/note_stamp.rs` | Signed canonical grammar; `stamp_note_text(text, stamp, signer)`; vectors above |
| `src/native/records/render.rs` | `render_note_bullet` and the request structs carry `note_signer: Option<&str>`, next to `note_stamp` |
| `src/native/records/plan.rs` | `RecordCreateRequest`/`RecordUpdateRequest` gain `agent: Option<&AgentSignature>`, next to `now` |
| `src/native/capture/record_note.rs` and capture entry | Resolve once per capture run; thread it into both record items |
| `src/native/records/notes_section.rs` (tidy) | Always passes no signer; accepts signed canonical |
| `records` and `capture` CLI output | `agent` JSON field, human line, warnings |

**Capture latency:** a few environment lookups on a config bob already loads. The Mac
lane never has agent variables. This stays well inside
`decisions:capture-keystrokes-have-latency-budgets`.

### 8. Docs, memory, and decisions

- **`docs/records.md`:**
  - add a new "Agent-signed notes" section;
  - amend the "kept verbatim" sentence in "Updating notes" and "Capture" for R4;
  - amend the "Tidying record Notes" grammar.
- **`docs/reference/configuration.md`:**
  - add an `### agents` key section;
  - add `BOB_AGENT` to the `BOB_*` table;
  - list `agents.detect` variables under "Other runtime environment".
- **`docs/reference/json-outputs.md`:** the `agent` field and the new warnings.
- **`docs/reference/vault-format.md`:** the lead grammar.
- **New decision** (file it via `/sase_memory_write`): **"Agent Notes Are Signed At
  Write"** (`agent-notes-are-signed-at-write`).
  - *Claim:* an authored record note bob writes under a detected agent carries
    `· 🤖 NAME` inside its italic lead. Detection is a config-ordered list of
    environment variables plus a `BOB_AGENT` override. bob knows no agent tool by name.
    Maintenance rewrites never sign, and history is not backfilled.
  - *Rejected alternatives:* a CLI flag, host or Git inference, built-in vendor
    variables, and trailing fields or tags.
  - *Cost:* about 20 extra characters on agent lines, plus a residual gap for agents
    that bypass bob.
  - *Reopens when:* signatures are wanted on notebook or task notes, or SASE publishes a
    standard run-name variable.
  - It links `task-log-entries-are-stamped-at-write`.
- **Glossary:** a new term **Agent Signature** (aka agent mark, 🤖 signature). Mention
  it in **Record Note**.
- **R8 follow-up:** a memory note or skill line telling agents to write record notes
  only through `bob records update -n` / capture. File it with `/sase_new_task` as a
  `memory` bead rather than editing memory from a research run.

### 9. Tests

- **Unit tests in `note_stamp.rs`:** every row of the §4 table, plus idempotence and
  multibyte safety.
- **Unit tests in `agent_signature.rs`:**
  - list order and first match wins;
  - blank and falsy values skipped;
  - bare truthy → `agent`;
  - `label` override;
  - invalid name → `agent` plus a warning;
  - `BOB_AGENT` precedence;
  - `BOB_AGENT=0` beats a set `SASE_AGENT_NAME`;
  - no config means no signature.
- **CLI integration:**
  - `BOB_AGENT=research.91.cld bob records update … -n x -d -f json` shows the signed
    line and the `agent` object;
  - the same run without it is byte-identical to today;
  - a bulk capture touching two records signs both with one signature;
  - `records tidy -a` over signed notes is a no-op.

### 10. Rollout

1. **bob-cli:** land the change and let the daily train ship it. Agents never touch
   `Cargo.toml`/`CHANGELOG.md`
   (`decisions:bob-cli-releases-ride-a-daily-train`).
2. **chezmoi:** add the `agents:` block, then `chezmoi apply` on apollo, athena, and the
   Mac. The order between steps 1 and 2 doesn't matter, because older bob ignores the
   key.
3. **Version skew:** an *older* bob that is fed a signed line would double-stamp it.
   This happens only if someone passes a signed line back in, so update all three hosts
   on the same train.
4. **Optional phase 2 (polish only):** Bob Ledger Tools could paint `🤖 NAME` in a
   record's note lead as a small muted chip, with a hover showing "Written by agent
   research.91.cld". This is rendering only: the stored bytes stay readable plain
   Markdown, so it is never required for correctness.

## Risks, and how the design answers them

| Risk | Answer |
| --- | --- |
| Your shell inherits an agent's environment, and your note gets signed | `BOB_AGENT=0` for that run. In practice your Obsidian, Mac Capture, and terminals never carry `SASE_AGENT_NAME` |
| An agent edits a record file directly and skips bob | Unsolvable inside bob. R8 instructs agents. `bob records check` cannot know authorship |
| An agent pre-stamps text to look human | R4 signs canonical input too |
| Odd or hostile name breaks the Markdown | Name grammar; fallback to `agent` plus a warning that never prints the value |
| A misconfigured `env` points at a secret (e.g. a token) | Documented: "the value is written into your vault"; 64-character cap; the warning never echoes values |
| `agent_name` collides across projects (`research.8z.cld` exists in both sase and bob-cli) | The note's minute plus the album's project narrows it to one transcript. Adding a project tag would make every lead longer, which isn't worth it |
| Notes from before the change stay ambiguous | Accepted (R7). The signature is reliable from day one onward |
| `ssh` drops `SASE_AGENT_NAME` (only `LC_*` survives) | Not relevant for record notes today, because agents run bob locally. If needed, add `- env: LC_SASE_AGENT` with `label: agent` |

## Open questions for Bryan

1. **R4: sign pre-stamped canonical input?** I recommend yes: a stray 🤖 is cheaper than
   a missing one. If you would rather keep "canonical is verbatim" absolute, the
   alternative is to sign only bob-minted leads.
2. **Fallback variables:** do you want `AI_AGENT` (label `agent`) in your config, so a
   plain Claude Code or Codex session outside SASE still gets a 🤖? I recommend yes.
3. **Phase 2 chip:** is the plain italic lead enough, or do you want the Ledger Tools
   chip?
4. **Scope after v1:** should notebook notes (which have `[created::]`) and task note
   bullets written by `bob capture @route+id` get signatures next? The shared resolver
   makes that a small follow-up. Each would need its own format decision.

## Sources

- bob-cli source at `7c59e5dd`:
  - `src/native/records/note_stamp.rs`, `render.rs`, `plan.rs`, `notes_section.rs`;
  - `src/native/task_log_stamp.rs`, `src/native/capture/record_note.rs`;
  - `src/native/config/mod.rs`, `src/native/env.rs`;
  - `docs/records.md`, `docs/reference/configuration.md`.
- Memory:
  - `decisions:task-log-entries-are-stamped-at-write`,
    `decisions:album-tracks-are-stored-projections`,
    `decisions:mac-capture-is-a-thin-client`,
    `decisions:bob-cli-releases-ride-a-daily-train`;
  - `glossary:record-note`, `glossary:note-bullet`.
- bob-plugins at `origin/master`: grep for stamp and dated-note parsing found only the
  album schema's `dated_notes` toggle.
- Vault: `bob.md` (the task and its notes), `sase_blog_zettel/*.md` (note counts),
  and the album frontmatter (`dated_notes`).
- Dotfiles: chezmoi `home/dot_config/sh/sase_agent_sudo_guard.sh` and
  `home/dot_config/zsh/agent_alias_guard.zsh`.
- SASE chats, 202612 (`bob records update` usage).
- Web:
  - [agents.md issue #136: Standardize AI_AGENT](https://github.com/agentsmd/agents.md/issues/136)
  - [@vercel/detect-agent README](https://cdn.jsdelivr.net/npm/@vercel/detect-agent@1.2.3/README.md)
  - [is-ai-agent crate](https://docs.rs/crate/is-ai-agent/latest/source/README.md)
  - [agenthint detection spec](https://pypi.org/project/agenthint/)
  - [Assisted-by trailer convention](https://tessl.io/registry/skills/github/fluxcd/agent-skills/commit-assisted-by)
  - [IETF draft: identity-attributed commits](https://datatracker.ietf.org/doc/draft-morrison-identity-attributed-commits/)
