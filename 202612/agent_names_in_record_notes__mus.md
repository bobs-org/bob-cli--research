# Agent Names in Record Notes — research (`__mus`)

Task: `^agent-names-in-record-notes` in `~/bob/bob.md`:

> Make it so sase agent names get added (after the datetime somewhere) to record
> notes when agents add note bullets!
> - generic, not coupled to sase
> - idea: environment variables named in Bob's config; when found, an agent is
>   running the command

Goal of this report: decide the best implementation, critique the plan, adjust
requirements where justified, and recommend a solution. Independent research;
no peer report consulted.

## 1. What the task means (narrow reading)

"Record notes" = `Record Note` (`type: [[record]]` album items), not the verb
"to record notes". Evidence:

- The vault already has a dated-note stamp rule for exactly this surface:
  `docs/records.md` § "Notes" / "Updating notes" / "Capture": with
  `dated_notes: true`, each first-level ordinary note bullet carries the write
  minute as an italic lead, `- *YYYY-MM-DD HH:MM* — body` (`BOB_NOW` when set).
- The writer is one shared helper, `stamp_note_text` in
  `src/native/records/note_stamp.rs`, called from `render_note_bullet` in
  `src/native/records/render.rs`. `plan.rs` builds one `note_stamp` per
  gesture (`task_log_stamp(request.now)`) and passes
  `record_type.dated_notes.then_some(stamp)` for both create (~line 299) and
  update (~line 1291). Capture record items share the same path, one clock read
  per gesture.
- The reader side is `classify_note_text` / `NoteLead::{Canonical, DateColon}`
  plus `restamp_dated_notes` in `src/native/records/notes_section.rs` and
  `bob records tidy` (restamps `YYYY-MM-DD: body` to the italic lead;
  `dated_notes: false` albums untouched).

So "after the datetime somewhere" can only mean: inside (or just after) that
italic minute lead on first-level `## Notes` bullets of `dated_notes: true`
albums, written via `bob records new | update` and `bob capture @album/...`.

Out of scope until stated otherwise: task `WORK LOG` / `SCHEDULE LOG` /
`ROTTEN LOG` entries (`src/native/capture_work_log.rs`,
`src/native/task_log_stamp.rs`), notebook bullets, project-note `## Notes`.
They share the minute-stamp idiom but have different grammars and owners
(`decisions:task-log-entries-are-stamped-at-write` fixes one stamp per
gesture for task logs). Extending attribution there is a separate change.

## 2. Current state of the code

- Stamp format: `*{stamp}* — {text}` where `stamp` is `%Y-%m-%d %H:%M`
  (`task_log_stamp`). `classify_canonical` requires byte 0 `*`, 16-char
  minute stamp validating via `parse_task_log_stamp` (zero-padded, date +
  time, real calendar date), then `* — `, then nonblank body. Anything else
  falls to `DateColon` (backdate `YYYY-MM-DD[: HH:MM]: body`, time defaulting
  to `00:00`) or to fresh-stamp-with-minute.
- Idempotency rule (docs + code agree): a valid canonical lead is kept
  verbatim; date-colon is rewritten; anything else gets the write minute.
  Nested bullets stay unstamped. Bold first-level groups become `##` sections
  (or select one via `- #section`), not notes.
- Config: global YAML at `BOB_CONFIG_FILE` / `$XDG_CONFIG_HOME/bob/config.yml`
  / `~/.config/bob/config.yml` (`src/native/config/mod.rs`,
  `docs/reference/configuration.md`). Top-level noun sections
  (`timezone:`, `properties:`, `plan:`, `types:`, `gkeep:`, `gcal:`, `gmail:`,
  …). There is no live global `records:` section (leftover `records:` keys
  are ignored; album schema lives in album notes). So agent attribution
  belongs as a new global section, not per-album.
- Env-var precedent is mixed. `BOB_NOW`, `BOB_DIR`, `BOB_CONFIG_FILE`,
  `BOB_DAY_FILE` are first-class runtime inputs (`src/native/env.rs`).
  `BOB_NOW`/`DATE`/live clock precedence is documented. But SASE coupling
  already exists in one place: `current_agent()` in
  `src/native/plugins/deploy.rs` reads hardcoded `SASE_AGENT_ID`. The task
  explicitly rejects repeating that pattern: no hardcoded SASE variable in
  the record-note writer.
- Live proof the mechanism has a source value: this session has
  `SASE_AGENT_NAME=research.91.mus`
  (and `SASE_AGENT_PLANNED_NAME`). A generic design reads whatever names the
  config lists — `SASE_AGENT_NAME` would just be Bryan's configured entry,
  not a bob hardcoded string.

## 3. Critique — is this a good idea?

Yes, with guardrails. Worth doing because:

1. **Provenance.** Several SASE agents now write to the same vault in one
   day. A dated note without an author is ambiguous the next morning
   ("who tasted this ramen — me or the lunch-research swarm?").
2. **Debugging.** When a capture batch writes a bad note, the stamp alone
   does not say which agent invocation to reproduce. The name closes that loop.
3. **Accountability without surveillance.** Attribution is per-bullet and
   human-readable, not a hidden sidecar.

Reasons to be careful (each drives an adjustment in §4):

1. **Noise is the failure mode.** Most notes are Bryan's. Any format that
   taxes every human note (extra glyphs, wider rows, broken alignment) loses
   more than it gains. Default must be "humans see zero change".
2. **Grammar churn.** Dozens of render/plan/tidy tests pin the exact
   `- *STAMP* — body` bytes, and Dataview/Tasks-adjacent tooling parses that
   lead. A careless spelling (`@agent` inside body, agent after `—`)
   collides with mentions, routes (`@dir/`), and `+stem` record refs. The
   agent token must live in the lead, with a separator that is already a
   vault idiom and never a route sigil.
3. **Untrusted input.** Env vars are attacker-adjacent (long, multiline,
   markdown-breaking). Attribution must sanitize and degrade to "no
   attribution + warning", never refuse the batch or mangle the note.
4. **Round-trip stability.** Today's rule "canonical is kept verbatim" must
   extend to "canonical-with-agent is kept verbatim", or the next
   `tidy`/`sync`/`capture` will double-stamp or strip the name.

## 4. Requirement adjustments (called out)

1. **Scope v1 to dated record notes only.** Non-dated albums have no
   datetime to attach after; task logs/notebooks keep today's bytes. A
   follow-up can reuse the same resolver for work-log leads if Bryan wants
   it — do not bundle it here (different decision,
   `decisions:task-log-entries-are-stamped-at-write`, different readers).
2. **Default off, opt-in by config.** No config entry (or no listed var set)
   ⇒ byte-identical output to today. This protects every human note and
   keeps the change additive per the release-train rule (never edit
   `Cargo.toml`/`CHANGELOG.md`; mark contract breaks with `!` if any JSON
   gains a field).
3. **First non-empty wins; warn, never refuse.** If the value is missing,
   empty, whitespace-only, or fails sanitization, write the note exactly as
   today (optionally one stderr warning). A note must never be lost because
   an agent name was weird.
4. **No backfill.** Existing notes keep their bytes. `tidy` restamps
   date-colon leads as today but never invents or strips an agent token.
5. **One stamp + one agent per gesture.** All notes in one `capture` /
   `records new|update` share the same minute and the same resolved agent,
   mirroring the task-log "one gesture, one stamp" rule.
6. **No new CLI flags in v1.** The task asks for config-named env vars;
   that alone covers agents, humans, and tests (`BOB_NOW`-style overrides
   already exist). A `--agent/--no-agent` override can come later if Bryan
   asks; adding flags now grows `cli_rules.md` surface for no v1 need.

## 5. Design options considered

### 5.1 Where the name goes (beauty + parsability)

| Option | Example | Verdict |
| --- | --- | --- |
| A. Inside italics, middot | `- *2026-12-11 09:00 · research.91.mus* — body` | **Recommend.** One italic span; `·` is already the vault's lead separator (`STAMP · TRANSITION` in schedule logs). No route/`@` collision. Sorts and scans like today. |
| B. Outside italics, `@` before dash | `- *2026-12-11 09:00* @mus — body` | Reject. `@` reads as a mention/route; breaks the "lead is one italic span" assumption every reader and test pins. |
| C. After dash, bracketed | `- *2026-12-11 09:00* — [mus] body` | Reject. Pollutes the body; Dataview/body searches now see a token that is not prose. |
| D. Parenthesized after stamp | `- *2026-12-11 09:00* (mus) — body` | Tolerable but noisier than A and introduces a second parenthesization idiom. Runner-up only. |

Beauty note for A: in Obsidian the whole `date · name` renders as one muted
italic lead, then the em-dash, then prose. Human notes (no agent) render
exactly as today — the eye only pays when an agent was there. The `·`
(U+00B7) matches schedule-log leads, so the vault gains one separator idiom,
not two.

### 5.2 Config shape (generic, not SASE-coupled)

Recommended (new global section; exact key name is the one bikeshed, semantics
are what matter):

```yaml
# Who I am when an agent runs bob. First non-empty wins. Unset/empty = human.
agents:
  env_vars: [SASE_AGENT_NAME]
```

- `agents.env_vars`: ordered list of env-var names to probe. bob reads them
  in order at write time and uses the first value that is non-empty after
  trim. Bryan puts `SASE_AGENT_NAME` (or several fallbacks) here; bob never
  hardcodes any of them.
- Alternatives rejected: hardcoding `SASE_AGENT_ID`/`SASE_AGENT_NAME`
  (repeats the `plugins/deploy.rs` coupling the task forbids); a free-form
  `agent_name: "..."` literal in config (leaks identity into a dotfile and
  cannot vary per-invocation); per-album `dated_notes` sibling keys
  (attribution is about *who runs bob*, not about the album).
- Validation: unknown top-level keys already warn-or-ignore per section;
  follow the existing `load_*_config` pattern: non-string entries and empty
  lists are config errors pointing at the file; an absent section is fine.

### 5.3 Sanitization (reliability)

Agent value pipeline: `trim` → must be non-empty → must match
`[A-Za-z0-9._-]{1,64}` (dots for `research.91.mus`, hyphens/underscores for
slugs) → otherwise treated as unset for this gesture. Rationale: this
alphabet cannot close the italic, inject `—`/`·`/`*`/newlines, fake a second
stamp, or form a wikilink/route. Anything else degrades to unattributed
rather than refusing the batch — notes land even when the harness passes
garbage.

### 5.4 Reader/writer touch points

- Writer: `stamp_note_text(text, stamp)` gains an `Option<&str>` agent (or a
  tiny struct `{stamp, agent}`); `render_note_bullet` threads it through;
  `plan.rs` create + update resolve the agent once per gesture alongside
  `task_log_stamp(now)` and pass it only when `dated_notes` is true.
- Reader: `classify_canonical` accepts `*STAMP*` and
  `*STAMP · agent*` (agent validated against the same alphabet; invalid ⇒
  not canonical ⇒ falls through to today's re-stamp path, which then
  preserves the raw text after the fresh stamp — never silently drops
  prose). `DateColon` backdates stay agent-free unless the author typed a
  name in the body (body is opaque).
- `restamp_dated_notes` / `tidy` / `check`: preserve a valid agent suffix
  byte-for-byte; never add one during restamp (restamp is a human-driven
  normalization, not a new write); `capture-parse` / `--dry-run` previews and
  JSON show the same bytes commit writes (additive `agent` JSON field only
  if the JSON contract needs it — prefer deriving it from the lead string
  to avoid a contract break).
- Tests to add/update: `note_stamp` vectors (plain, canonical kept, agent
  canonical kept, invalid agent treated as prose, backdate forms);
  `render` dated Writer vectors; `plan` create/update with env set/unset
  (via the existing `TestEnvGuard`, never process env); `tidy`/`notes_section`
  preservation; one capture assembly test proving one agent per batch.

## 6. Recommended solution

Ship v1 as: **config-ordered env-var attribution, inside-italics middot
format, dated record notes only, default off.**

1. Add global config:
   `agents: { env_vars: [...] }` (docs in
   `docs/reference/configuration.md`, behavior in `docs/records.md` +
   capture record section). Absent ⇒ today's output.
2. At write time (records create/update + capture record items only):
   resolve first non-empty trimmed env value, sanitize to
   `[A-Za-z0-9._-]{1,64}`; on success stamp
   `- *YYYY-MM-DD HH:MM · <agent>* — body`; else stamp as today.
3. Update `classify_canonical` + tidy/check to round-trip the new lead
   verbatim; share one stamp+agent per gesture; never backfill.
4. Cover with the unit + plan + capture tests above; run the repo's own
   gates (`just check` or the configured docs/test gates) before done.
5. Document the one-line Bryan setup:
   `agents: { env_vars: [SASE_AGENT_NAME] }`, plus the sanitization rule and
   the "humans see no change" guarantee.

Explicit non-goals for v1: task work/schedule/rotten logs, non-dated albums,
CLI flags, JSON contract breaks, backfill/migration, per-album agent lists.

## 7. Open questions for Bryan

1. Is `·`-inside-italics (option A) acceptable, or do you prefer the
   parenthesized runner-up for non-Obsidian readers (plain-text grep)?
2. Should the JSON for `capture-parse` / `records new|update --dry-run`
   expose a parsed `agent` field, or is the lead string enough (avoids a
   `!` contract break)?
3. Any second fallback var to list after `SASE_AGENT_NAME` (e.g. a generic
   `BOB_AGENT`), or exactly one entry?
