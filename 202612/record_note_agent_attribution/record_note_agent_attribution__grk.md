# Agent names on dated record notes

Researcher: `grk`. Independent swarm report. Do not treat this as the synthesis.

- **Question:** How should Bob add SASE agent names after the datetime when agents append note bullets on record notes? Critique the env-var-in-config sketch, adjust requirements where justified, and recommend a solution that is intuitive, reliable, and beautiful.
- **Task:** `^agent-names-in-record-notes` in `~/bob/bob.md` (created 2026-12-11, Next).
- **Evidence:** glossary Record Note, Note Bullet, Record Card, Record Link, Work Log, Capture; `decisions:task-log-entries-are-stamped-at-write`, `decisions:mac-capture-is-a-thin-client`, `decisions:task-block-anatomy`, `decisions:bob-cli-releases-ride-a-daily-train`, `decisions:record-plus-names-a-sibling`; `docs/records.md`, `docs/reference/vault-format.md`, `docs/reference/json-outputs.md`, `docs/reference/configuration.md`, `docs/reference/plugins/{record-card,cabinets}.md`, `docs/reference/mac-capture/capture-previews.md`; bob-cli `src/native/records/{note_stamp,render,plan,cli,tidy}.rs`, `src/native/plugins/deploy.rs` (`current_agent`), `src/native/config/{mod,capture}.rs`, capture grammar 48; bob-plugins `RECORD_LINK_INDEX_ITALIC_STAMP` in `plugins/bob-ledger-tools/src/242ib-plugin-record-links-model.js`; bob-mac-capture `RecordNoteStampLead.swift`, `RecordNotePreviewView.swift`; live SASE env on this turn; live vault albums `sase_blog_zettel` and `eat`; SASE `SASE_AGENT_NAME` export in `src/sase/axe/run_agent_directive_identity.py` and `src/sase/agent/identity.py`.
- **Date of evidence:** 2026-12-11 (bob-cli `7c59e5dd`, capture grammar 48).
- **Peer reports:** not consulted (per swarm instructions).
- **Figures:** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config, DejaVu Sans.

| Figure | Size | Fit |
| --- | --- | --- |
| Actor resolution | 675.108 × 562 px | 96.7% |
| Stamp anatomy | 634.016 × 481 px | 100.0% |
| Ship order | 470.938 × 438 px | 100.0% |

---

## Bottom line

**Yes — this is a good idea, and I would ship it.** Agent-written observations on dated record notes are already a real corpus, and the write-minute stamp is not enough to tell them apart. The Rec pass on `sase_blog_zettel` wrote **73 notes at the same minute** (`2026-12-07 12:57`). A later integration pass wrote **71 notes at `2026-12-08 19:17`**. Datetime says *when*. It does not say *who*.

**Keep the env-var-in-config detection. Change the stored grammar, the config key, and the ship order.**

Three constraints make it intuitive:

1. **The name is metadata, not the observation.** It belongs in the muted italic lead next to the write minute, in the same `STAMP · extra` pattern Schedule Log already uses. The body — including zettel's `🤖 **Rec:** …` prefix — stays the reading line.
2. **Bob never mentions SASE.** Host config lists environment *names*. Their *values* are the actor. Default is off, so Mac Capture, tests, and a human shell stay unattributed even when a SASE agent is compiling bob.
3. **Readers land before writers.** Mac's stamp splitter and the Links-cabinet date regex require `*YYYY-MM-DD HH:MM* — ` today. Extend those parsers first, then emit the new lead, then turn the feature on with one config line.

Closing an assigned-task status, a 🤖 stamp prefix, a `[by::]` field, or hardcoding `SASE_AGENT_NAME` is **not** the right v1.

---

## Critique of the plan

The plan as stated in `^agent-names-in-record-notes`:

> Make it so sase agent names get added (after the datetime somewhere) to record notes when agents add note bullets.
>
> Implement this in a generic way that does not couple bob with sase in any way.
>
> One way: specify environment variables in Bob's config that, when found, indicate that an agent is running the given command.

**The idea is good.** Agents already file dated notes through `bob records update -n` and capture. Bryan already reads those bullets as a timeline. The missing fact is authorship. The decoupling constraint is the right one: bob-cli already has a cautionary coupling in plugin deploy, which reads `SASE_AGENT_ID` (`src/native/plugins/deploy.rs` `current_agent`). On this live agent turn `SASE_AGENT_ID` is **unset**. The name that SASE actually exports is `SASE_AGENT_NAME=research.91.grk`, with `SASE_AGENT=1` as a boolean marker. SASE's own tree has **no** `SASE_AGENT_ID` symbol. Hardcoding a SASE variable is how you stamp the wrong thing, or nothing.

**"When found" is the wrong half of the env idea.** Presence of `SASE_AGENT=1` only tells you an agent is running. The value is `1`, which would look absurd in a note lead. The configured variable's **value** has to be the actor string. Configure `SASE_AGENT_NAME`, never `SASE_AGENT`.

**"After the datetime somewhere" is too loose for a format Bob already owns.** Dated albums stamp first-level ordinary notes as `- *YYYY-MM-DD HH:MM* — body` (`docs/records.md`, `note_stamp.rs`, vault-format). Three consumers already parse that exact prefix:

| Consumer | What it assumes |
| --- | --- |
| `classify_canonical` in `note_stamp.rs` | `*` + 16-char stamp + `*` + ` — ` + nonempty body |
| Mac `RecordNoteStampLead.split` | byte positions: `chars[1+16] == "*"`, then space + em dash + space |
| Plugin `RECORD_LINK_INDEX_ITALIC_STAMP` | `^\s*\*(YYYY-MM-DD)(?:[ T]HH:MM(?::SS)?)?\*\s*—\s*` |

If the actor lands *after* the em dash, those parsers keep working and the name becomes the start of the observation. On zettel that collides with `🤖 **Rec:**`, `⚓ Anchor`, and `PROPOSED CLAIM:` — body prefixes that are already doing a job. If the actor lands *inside* the italic lead, the observation stays clean and the parsers need a tolerant extension.

**Host `records:` is a trap.** `docs/records.md` says a leftover `records:` key in host configuration is ignored; albums own schemas. A new `records.actor_env` in `~/.config/bob/config.yml` would silently do nothing. The key has to be a new top-level block.

**Per-command env maps are more machinery than the problem.** The writers that append dated notes already share `stamp_note_text`. Detect the actor once per process, pass it into that stamp helper. `bob plugins sync` should not grow a note stamp just because an env is set.

**Default-on would poison tests.** This research turn has `SASE_AGENT_NAME` in the environment. If bob hardcoded that name, every `just check` run by an agent would restamp fixture notes unless every test cleared the var. Default-off config makes the feature opt-in and keeps CI honest.

---

## Adjustments to the requirements

Call these out as changes to the request as written.

**ADJ-1 — The env value is the actor, not a presence bit.** `actor.env` is a list of environment variable names. The first nonempty value that passes the sanitizer wins. Do not treat "the variable exists" as enough, and do not bind `SASE_AGENT` (value `1`).

**ADJ-2 — Zero SASE strings in bob-cli source.** No default `env` list. Feature is off until Bryan adds:

```yaml
actor:
  env:
    - SASE_AGENT_NAME
```

That one line is the only SASE coupling, and it lives in host config (chezmoi), not in bob.

**ADJ-3 — Top-level `actor:`, never host `records:`.** `records:` in `config.yml` is ignored. `capture:` is the wrong home because `bob records update -n` is a primary agent path and is not capture. `actor:` is process identity for any writer that asks.

**ADJ-4 — Store the name inside the italic lead.** Canonical dated note:

```text
- *YYYY-MM-DD HH:MM* — body
- *YYYY-MM-DD HH:MM · actor* — body
```

The extra is ` · ` (space, middle dot U+00B7, space) plus the actor, still inside the same `*…*`, still before ` — `. That is the Schedule Log interior (`*STAMP · TRANSITION*`), applied to record notes. Human eat notes keep today's form. Agent zettel notes become:

```markdown
- *2026-12-07 12:57 · research.91.grk* — 🤖 **Rec: ⚓ Anchor** · 5A · [[lib/chat/sase_blog_zettel_anchor_fold_triage.pdf#page=9|triage p.9]] #hide
```

**ADJ-5 — Do not backfill, and do not restamp authorship.** A note that already classifies as canonical (with or without an actor) stays verbatim. `bob records tidy` still only rewrites valid date-colon leads, and the rewrite *may* add the current actor because that path goes through `stamp_note_text` for a *new* canonical lead. Date-colon restamp during tidy is a new write, so attaching the current actor is consistent. Existing italic leads never gain an actor later. No vault-wide rewrite of the Rec batch.

**ADJ-6 — First-level ordinary dated notes only.** Nested children stay unstamped (today's rule). Section-selector children under a `##` group also stay unstamped (today's gap; do not expand it here). Albums with `dated_notes: false` gain no new grammar. `^prj` `## Notes`, notebook bullets, and task Work Logs are out of v1. The resolver is shared so those surfaces can ask later.

**ADJ-7 — Sanitize the name at write.** Trim. Collapse interior whitespace to a single space, then **reject spaces**. Allow ASCII letters, digits, `.`, `_`, `-`, `@`, `/`, `+`. Require at least one letter (so `1` and `91` fail). Max 64 characters. Reject `*`, em dash, and the ` · ` delimiter. Invalid values are treated as absent: write a human stamp, do not refuse the capture. Authorship is optional metadata; losing a restaurant note because a wrapper exported garbage is worse.

**ADJ-8 — CLI `--actor` beats env.** `bob records new|update -A/--actor NAME` and `bob capture --actor NAME` (short alias on capture: the first free letter; `capture-complete` already owns `-A`). An explicit empty `--actor ''` suppresses ambient env, for a human running bob inside an agent workspace. One gesture, one actor, same as one write-minute for the whole batch (`docs/records.md`: one clock read per gesture).

**ADJ-9 — Ship tolerant readers, then writers, then the config line.** Mac `RecordNoteStampLead` and the cabinet italic regex must accept the optional ` · actor` interior while still parsing today's leads. Only then may bob emit the new form. Bryan's `actor.env` line turns it on last. If bob-cli ships first, Mac renders agent notes as verbatim unstyled lines and the Links cabinet drops their dates until the parsers land.

**ADJ-10 — Capture JSON stays additive.** Optional `actor` on added `note_files[].lines[]` is nice for VoiceOver and tests. It is not required for v1. The line `text` is the contract. Do not bump capture `grammar` (still 48); this is vault format, not a new capture token. Default-off means fixture snapshots do not move until a test opts in.

**ADJ-11 — Do not put 🤖 in the stamp.** Zettel already uses `🤖 **Rec:**` as an idempotency marker in the *body*. A second robot in the lead is noise. Identity is a name, not an emoji.

**ADJ-12 — Store the full `SASE_AGENT_NAME`.** `research.91.grk` is 15 characters and is the identifier SASE already puts on commits and beads. Do not shorten to `grk` (collides across swarms) and do not globalize to `bbugyi200.athena.research.91.grk` (too long for a muted lead). Preview may visually de-emphasize; bytes keep the whole name.

**ADJ-13 — Bryan is the implicit author.** Human notes, including Mac Capture, carry no actor. Eat's 65 stamped bullets stay `*YYYY-MM-DD 00:00* — …`. Only a configured, valid ambient name (or `--actor`) writes one.

**ADJ-14 — Out of scope for v1:** task-note stamps, notebook stamps, Work Log bylines, an assigned (`[@]`) task status (`^assigned-task-status` — Bryan already doubted it), writing inbound "notes by this agent" indexes, and fixing plugin-deploy's dead `SASE_AGENT_ID` read. That last one should reuse this resolver later; it is a follow-up, not this task.

---

## What happens today

### Stamp grammar

`dated_notes: true` albums (eat, tv, movies, adventures, subscriptions, word_of_the_day, sase_blog_zettel) stamp each new first-level ordinary note with the gesture's write minute:

```text
- *YYYY-MM-DD HH:MM* — body
```

`YYYY-MM-DD: body` backdates to `00:00`. `YYYY-MM-DD HH:MM: body` keeps that minute. A valid italic lead is kept verbatim. Nested bullets are unstamped. Capture, `bob records new`, and `bob records update -n` share `stamp_note_text`. One gesture, one clock.

### Live vault, 2026-12-11

| Album | Records | Stamped first-level notes | `🤖` in the body | Same-minute collisions |
| --- | ---: | ---: | ---: | ---: |
| `sase_blog_zettel` | 75 | 287 | 73 | 19 minutes, worst `2026-12-07 12:57` × 73 |
| `eat` | 107 | 65 | 0 | mostly imported `00:00` dates |

The 73 Rec bullets are hidden `#hide` notes with a shared minute. Opening any one of them, you cannot tell which agent wrote the later `⚓ Anchor` / `PROPOSED CLAIM` bullets at `2026-12-08 19:17` (71 notes) without reading git or chat transcripts. That is the product gap.

Agents already invented a *content* marker (`🤖 **Rec:**`), not an identity marker. The two jobs should not share a glyph.

### Identity the process already has

This turn's environment (truncated):

| Variable | Value | Role |
| --- | --- | --- |
| `SASE_AGENT` | `1` | boolean "an agent is running" |
| `SASE_AGENT_NAME` | `research.91.grk` | concrete turn name |
| `SASE_AGENT_ID` | unset | **not a SASE variable** |
| `SASE_AGENT_PLANNED_NAME` | `research.91.grk` | planned name, same here |

SASE sets `SASE_AGENT_NAME` in `run_agent_directive_identity.py`. Discovery in `sase/agent/identity.py` prefers that var, then `agent_meta.json`. Plugin deploy's `current_agent()` would record nothing for this turn.

### Preview and cabinets

Mac Capture already styles stamp leads as italic secondary with monospaced digits and strips asterisks for VoiceOver (`capture-previews.md`, `RecordNoteStampLead.swift`). The splitter is positional: it will **not** parse `*STAMP · actor* — body` until it is taught the optional interior. Until then those lines fall through to verbatim rendering and lose the muted stamp.

The record-card Links cabinet takes its neighbour date from the newest first-level bullet matching the italic stamp prefix (`docs/reference/plugins/record-card.md`; `RECORD_LINK_INDEX_ITALIC_STAMP`). An interior actor breaks that regex on new notes only. Old human notes keep matching.

### Mac Capture is a thin client

`decisions:mac-capture-is-a-thin-client`: bob owns validity and bytes; Mac renders `note_files[].lines[].text`. GUI capture does not inherit SASE env, so Bryan's restaurant notes will not pick up an actor by accident. That is a reliability feature of the env approach, not a gap.

---

## Alternatives I considered

| Approach | Verdict |
| --- | --- |
| Hardcode `SASE_AGENT_NAME` in bob | Couples the two projects. Plugin deploy already picked the wrong SASE var. Reject. |
| Presence of `SASE_AGENT=1` as the trigger, plus a second name var | Two knobs, and `1` is a footgun if someone lists the boolean var. Reject for v1. |
| Require `--actor` on every agent command | Reliable, easy to forget. Agents already call `bob records update -n` without extra flags; the Rec pass would have shipped anonymous again. Env is the automatic path; the flag is the override. |
| `BOB_ACTOR` as a hardcoded bob-owned env | Fine as *one of* the configured names, not as a special case in source. Bryan can list `BOB_ACTOR` then `SASE_AGENT_NAME` if he wants a wrapper-friendly override. Do not privilege it in Rust. |
| Actor after the em dash (`*STAMP* — actor · body`) | Old Mac and cabinets keep working on day one. The name becomes the start of the observation and fights `🤖 **Rec:**`. Worse long-term bytes for a one-day parser window Bryan controls. Reject. |
| `[by:: research.91.grk]` inline field | Queryable, ugly, Dataview noise on every zettel bullet, and it is not "after the datetime". Reject. |
| Wikilink to an agent page | There is no agent record album, and `+stem` is already sibling-record syntax (`decisions:record-plus-names-a-sibling`). Reject. |
| 🤖 prefix in the lead | Collides with the Rec marker. Identity is a name. Reject. |
| Assigned task status (`[@]`) | Different problem (lane of work in progress). Bryan already wrote "maybe an agent log bullet would be better" on `^assigned-task-status`. Do not fold it in. |
| Stamp every note bullet (tasks, notebooks) | No datetime lead to hang the name on without inventing a second grammar. v1 stays on dated record notes. Share the resolver. |
| Plugin-only chip, bytes unchanged | Beautiful in Reading view, invisible in git, Mac, tracks, and editions. Authorship has to survive plugins-off. Store it. |

---

## Recommended solution

### Detection

A tiny host-config block, independently loaded like `capture:` / `gaps:` (a bad sibling key does not take this one down):

```yaml
# ~/.config/bob/config.yml
actor:
  env:
    - SASE_AGENT_NAME
```

Resolution, once per process, reused by every dated-note writer:

1. If `--actor` is present and nonempty after sanitize → that name.
2. If `--actor` is present and empty → no actor.
3. Else walk `actor.env` in order; first sanitized nonempty value wins.
4. Else no actor.

![How Bob decides the actor](actor_resolution.png)

**Caption.** The flag is the explicit path. Configured environment values are the automatic path. Missing, empty, or unsanitary values leave the note unattributed, which is the human default.

### Stored grammar

Extend `note_stamp.rs` so a canonical lead is:

```text
*YYYY-MM-DD HH:MM* — body
*YYYY-MM-DD HH:MM · <actor>* — body
```

`classify_canonical` today takes 16 characters after the opening `*` and then a closing `*` + ` — `. After this change it still takes those 16 characters as the stamp, then an optional ` · ` + actor token, then the closing `*`. Invalid interiors fall through to "stamp with the write minute" (and actor, when resolving one) rather than being treated as already-canonical.

`stamp_note_text(text, stamp, actor)`:

| Input | Actor | Output |
| --- | --- | --- |
| `Spicy tuna was great` | none | `*STAMP* — Spicy tuna was great` |
| `Spicy tuna was great` | `research.91.grk` | `*STAMP · research.91.grk* — Spicy tuna was great` |
| `2025-07-03: Lunch` | `research.91.grk` | `*2025-07-03 00:00 · research.91.grk* — Lunch` |
| `*2025-07-03 18:30* — Dinner` | anything | verbatim (already canonical) |
| `*2025-07-03 18:30 · cdx* — Dinner` | anything | verbatim (canonical with actor) |

![Where the agent name sits](stamp_anatomy.png)

**Caption.** The write minute stays the italic anchor. The actor joins that muted lead. The observation after the em dash does not move.

This is additive vault format (`decisions:bob-cli-releases-ride-a-daily-train`): old notes remain valid; new notes may carry an extra interior. Writers emit only the two forms above. Readers accept both. No `!` in the commit subject unless a JSON field is removed or renamed, which v1 must not do.

### Surfaces

| Surface | Change |
| --- | --- |
| `bob records new\|update -n` | Pass resolved actor into `stamp_note_text` |
| `bob capture` / `--dry-run` | Same helper; planned `lines[].text` shows the actor so preview equals commit |
| Mac preview | Split `(stamp, actor?, body)`; stamp italic secondary monospaced digits; actor a second, slightly quieter italic; VoiceOver `"{stamp}, {actor}, {body}"` dropping asterisks |
| Links cabinet / record-card dates | Italic regex allows optional ` · <actor>` before the closing `*` |
| Tracks and reading editions | Copy bytes; they pick the actor up for free |
| `bob records tidy` | Date-colon → canonical may attach the current actor; existing italic leads untouched |
| Plugin deploy stamps | Unchanged in v1; later reuse `resolve_actor()` in place of `SASE_AGENT_ID` |

### Beauty rules (so the lead stays quiet)

- One italic span in source: `*STAMP · actor*`. Plugins-off, GitHub, and mobile already italicize it as a single muted lead.
- Mac and Reading view may paint the actor in a chip, but the chip is display-only (`decisions:task-block-anatomy`: marks are display-only; bytes never change for display).
- No bold actor. Zettel bodies already bold `**Rec:**`. Two bolds on one line shout.
- No extra emoji in the lead.
- Keep the em dash as the reading hinge. Everything before it is metadata; everything after it is the observation.

### Reliability rules

- Default config empty → agents compiling bob cannot taint fixture notes.
- Sanitize-or-omit, never sanitize-or-refuse, on ordinary note writes.
- One actor per gesture, matching one write-minute per gesture.
- Mac GUI has no SASE env → Bryan's captures stay human without a special case.
- `--actor ''` is the escape hatch when a human is inside an agent shell.
- Reader-then-writer-then-config, so a one-day train skew cannot unstyle the Rec-pass shape of notes.

![Ship order](ship_order.png)

**Caption.** Tolerant parsers land first so today's leads keep working. Bob starts emitting the actor next. Bryan's config line is the on switch, not a code constant.

### Docs

- `docs/records.md` and `docs/reference/vault-format.md`: the two canonical leads, the sanitizer, "no backfill".
- `docs/reference/configuration.md`: `actor.env` table. Example lists `SASE_AGENT_NAME` as *an* example, clearly a host choice.
- `docs/reference/cli/records.md` and capture help: `--actor`.
- `docs/reference/mac-capture/capture-previews.md` and the record-card / cabinets contracts: optional interior.
- Glossary Record Note: one sentence that dated notes may carry an actor in the italic lead.
- A decision record once accepted: "Dated record notes attribute agents in the italic lead, from configured env names."

### Tests that earn their keep

- Writer vectors in `note_stamp.rs` for none / valid / unsanitary / already-canonical / date-colon + actor.
- Capture dry-run with `actor.env: [BOB_TEST_ACTOR]` and that env set, asserting the planned markdown.
- The same dry-run *without* that config, **with** `SASE_AGENT_NAME` set in the process, asserting today's stamp (the default-off contract).
- Tidy: date-colon restamp; italic-with-actor left alone.
- Mac splitter tests for both leads and a rejected interior that contains `*`.
- Cabinet regex: date still extracts from `*2026-12-07 12:57 · research.91.grk* — …`.

---

## Is this a good idea?

**Yes.** The vault already has hundreds of agent-authored dated bullets on one album, batched so densely that time is a poor key. Bryan asked for names after the datetime; the italic lead is the place Bob already reserved for "facts about this row that are not the prose." Env-in-config is the right decoupling, once the value is the name and the key is not the ignored `records:` block.

I would not wait for a bigger "agent log" redesign, and I would not expand v1 onto tasks. Dated record notes are the surface that already has the datetime, the agent traffic, and the preview styling. Ship that loop so the next zettel pass is attributable on the day it lands.

---

## Suggested implementation cut

One epic, three repos, reader-first:

1. **bob-plugins + bob-mac-capture:** tolerant italic-lead parse; Mac split returns optional actor; cabinet date regex updated. Today's notes look identical.
2. **bob-cli:** `actor` config loader, `resolve_actor()`, `stamp_note_text` interior, `--actor` on records and capture, docs, tests. Still silent without config.
3. **chezmoi `config.yml`:** the `actor.env` list. Feature turns on. Next agent `bob records update -n` writes `*STAMP · research.91.grk* — …`.

Follow-up, not this epic: point plugin deploy's `current_agent()` at `resolve_actor()` so `.bob-deploy.json` stops looking for a variable SASE does not set.
