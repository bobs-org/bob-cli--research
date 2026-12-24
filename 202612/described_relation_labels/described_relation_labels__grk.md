# Relation labels need a meaning, not a second copy of the link

> **Research query:** Require every task relation label to have a description, and show that description wherever a label is shown (Obsidian and the capture panel included). Critique the idea, adjust the requirements that should change, and recommend a design.

## Recommendation

**Build it. Store one short sentence per label key in the relation journal, show that sentence under the label, and ask for it only when someone coins a new durable label.**

The idea is right, and the vault already proved why. `superseded by` and `obsoleted by` both cancel the source. Only the first moves tasks that were waiting on the source. The sentence that tells those two apart is already written, in `docs/task-relations.md` §17 and in the chezmoi comment above `cancel_labels`. Nothing that shows the label — the capture relation card, the Obsidian stage, the chip, `bob relations`, or shell completion — shows that sentence. A person, or an agent, chooses from the name and a `⊘ cancels` capsule.

Do not enforce this by refusing to parse a LINKS line, by blocking capture of a label the vault already uses, or by writing the sentence onto each of the 527 existing edges. Album fields already settled that shape: a missing definition is a warning, a new authored item must supply a sentence or an explicit opt-out, and the prose never changes matching or effects (`decisions:album-fields-carry-descriptions`). Relation labels should follow it, with three adjustments the album case did not need. One-off `||` labels are exempt. The contract field cannot be named `description`. The sentence lives in the preference journal, not in `config.yml`.

![The relation card asks only when a new durable label is coined. A one-off inserts with no debt. A known, configured, or reserved label inserts immediately and warns only when it has no meaning. Ctrl-M is the explicit opt-out.](gate.png)

*Figure 1. When the relation card asks. A new durable label is one that is not already in the catalog, not a configured effect label, and not a reserved chain label (`recurred from`, `recurred to`). One-offs never join that debt. Source: `gate.mmd`, Mermaid CLI 12.0.0 under the Highlights PDF config (SVG 745 × 736 px, fit 87.6%).*

![Capture relation card with a meaning under each label. Superseded by moves waiters. Obsoleted by frees them. The tinted line stays the effect.](card.png)

*Figure 2. The capture relation card, drawn from the shipped card (mint selection, live sentence, effect capsules) with one italic line added under each label. The `frees` capsule is a paint rule over today's `cancels_source` without `moves_dependents`, not a new effect. Mock source: `card.html`.*

## Critique

The request is a good product brief. Labels are short so pills and rows stay scannable. Several of them are neighbors with different effects, and the effect capsule does not say which neighbor to pick. Showing a boundary sentence at the moment of choice is the same move album choices already shipped.

Taking the brief literally would hurt.

| # | As written | Verdict |
| --- | --- | --- |
| 1 | Require every relation label to have a description | **Soften the gate. Keep the debt.** A brand-new durable label does not insert until it has a sentence or an explicit "leave undescribed." Labels already in the vault, including configured ones, keep linking and show an amber "Needs a meaning" until backfilled. See [A1](#requirement-adjustments). |
| 2 | "All" labels | **Carve out one-offs, mentions, and chain labels.** A `||` label is the note. `💬 mentions` is not a relation label. `recurred from` / `recurred to` ship with a sentence Bob owns. See [A2](#requirement-adjustments). |
| 3 | Call the prose a description | **Show a sentence. Name the field `meaning`.** RV1 forbids `description` in relation contracts because that word is already the task text. See [A3](#requirement-adjustments). |
| 4 | Display it in every UX that shows relation labels | **Keep, as one bob-authored string painted by each client.** Do not print it into the LINKS line, and do not give chips a second line. See [A4](#requirement-adjustments). |
| 5 | Lead the design so it is intuitive, reliable, and beautiful | **Keep.** Intuitive means the sentence answers "when do I pick this instead of its neighbor?" Reliable means the journal, additive JSON, and no effect change. Beautiful means one muted line under a strong label, with the effect keeping its own color. |

### Approaches I would not ship

| Approach | Why it loses |
| --- | --- |
| Put the sentence on each LINKS entry | `implemented by` is 321 edges. The sentence would be copied 321 times, the grammar in §3 would grow a second text span, and rename would have to rewrite prose as well as labels. |
| Require the sentence before any existing label can be used again | Capture of `implemented by` would stall until a backfill landed. Album fields rejected this: a copy gap must not stop the vault. |
| Store the sentence as a new key on the `cancel_labels` mapping | An unknown mapping key is skipped whole, and a skipped cancel label only links (`docs/task-relations.md` §17; `src/native/config/relations.rs`). An old bob on one host would silently stop cancelling `obsoleted by` until that host upgraded. The journal skip path is a warning on one malformed line, and hide/rename still fold. |
| Auto-invert the sentence when the card flips direction | `decisions:relation-equals-alias-and-flips` already rejected auto-inverting the label phrase. The sentence is about the stored label. The inverse pill keeps today's phrase and repeats the stored sentence in its tooltip. |
| Treat a one-off `||` label as missing prose | Six hidden labels in the live catalog have one use each, and several are already sentence-shaped (`Obsoletes?`, `polishes`, and longer fragments). Asking for a second sentence fights the one-off gesture in RV6. |
| Let the meaning change what the label does | The capsule and the config already own cancel, complete, merge, successor, and move-or-free. Prose that could override `dependents: free` would make the YAML comment a second policy language. |

## Evidence

### The vocabulary is small, and two neighbors are the whole brief

`bob relations -a -f json` on 23 December 2026, against the vault this host's bob reads:

| | |
| --- | --- |
| Labels | 17 |
| Links | 527 |
| Hidden | 6, each with one use |

Visible labels, most-used first:

| Links | Label | What the config makes it do |
| ---: | --- | --- |
| 321 | `implemented by` | completes the source, moves dependents |
| 76 | `superseded by` | cancels the source, moves dependents |
| 53 | `inspired by` | nothing |
| 26 | `merged into` | merges the source into the target |
| 20 | `verified by` | completes the source, moves dependents |
| 9 | `extended by` | completes the source, moves dependents |
| 8 | `duplicate of` | cancels the source, moves dependents |
| 4 | `starts after` | offers the source when the target is parked or done |
| 2 | `notes from` | nothing; `bob ref meet` writes it |
| 1 | `idea for` | nothing; one historical edge |
| 1 | `recurred from` | reserved chain label; hidden from suggestions |

The applied `~/.config/bob/config.yml` on this host does not yet list `obsoleted by`. The chezmoi source does, beside this comment:

> Use `superseded by` when T replaces S, so tasks waiting on S now wait on T; use `obsoleted by` when T makes S unnecessary, so those tasks are freed.

`docs/task-relations.md` §17 already carries the same choosing rule. The task `^relation-label-descs` was created in the same minute as `^obsoleted-by-relation` and depends on it. The description feature is how that comment reaches the card.

Three complete labels (`implemented by`, `verified by`, `extended by`) share one effect. The docs say what they do to status, and that `verified by` usually points at an open check. They do not say how the three differ. Those three sentences are the ones Bryan should confirm before a backfill writes them. The cancel pair does not need invention: the docs and the chezmoi comment already state it.

### Where a label lives today

A label is optional text on a LINKS entry, 1–40 characters after the writer normalizes it (`docs/task-relations.md` §3.2). The catalog is derived by scanning LINKS lines. It is not a file of definitions. One row per `relation_label_key` (trim, collapse spaces, strip one trailing colon, lowercase). Display spelling is the most-used form (`LabelRecord` in `src/native/relation_labels/mod.rs`).

Preferences are append-only events in `.bob/relations/<host>.jsonl`: `relation_label.hide`, `relation_label.unhide`, `relation_label.rename` (`src/native/relation_labels/journal.rs`). Fold is last-writer-wins. Bob is the only writer. An unknown `kind` is skipped as a malformed line, so a new `relation_label.meaning` event does not disturb hide or rename on an older bob (`decisions:relation-label-prefs-live-in-per-host-journal`).

Hiding removes a label from suggestions only. Typed use, chips, and counts stay (`decisions:relation-label-hide-is-suggestions-only`). Rename rewrites label spans everywhere and moves hidden state onto the new key unless the target already has explicit state (`decisions:relation-label-rename-rewrites-history`). A meaning should move by that same rule.

RV1, in §16, is explicit: never use the word "description" in relation code or contracts, because bob already uses it for task text. `RelationLabelSuggestion` has `label`, `key`, `inverse`, `count`, and the effect flags. It has no prose field. Shell completion builds its own row description from the count and the effect (`N links · completes source · moves dependents`).

### Where a label is shown

| Surface | What it shows today | What the meaning should do |
| --- | --- | --- |
| Capture relation card | Name, count, inverse, effect capsule, live sentence | One italic line under the name. The selected slot repeats the full sentence above the tinted effect line. |
| Obsidian relation-label stage | The same row language | The same two-line row. `Ctrl+M` is scoped to this stage. Command mode keeps `Ctrl+M` as "mark the next step." |
| Obsidian chips | Small-caps pill. Chips never change line height (§10). | Tooltip only: `implemented by — T is the work that carries S out…` |
| LINKED FROM pill | Inverse phrase, display-only | Tooltip names the stored label and repeats its sentence. Do not invent an inverse sentence. |
| Bob: Relation labels | Hide, unhide, rename | Edit the meaning in place. Group "Needs a meaning" first. |
| `bob relations` | Name, count, inverse, effect marks | Dim sentence on the row. Header gains `· N undescribed`. |
| zsh completion | `N links · …effect` | Append the sentence, truncated so the menu stays one line. The JSON field stays the full sentence. |
| Stored LINKS / LINKED FROM lines | The label span only | Unchanged. |

Bob Mac Capture is a thin client (`decisions:mac-capture-is-a-thin-client`). The card paints `meaning` from `capture-complete` and never writes a sentence bob did not send. Obsidian's `api.relationLabels` v1 grows the same additive field. Older clients ignore it. `schema_version` stays 1 (RV7).

Album choice descriptions are the visual precedent: one plain sentence, aim for 100 characters, never past 140, present tense, and a quiet line under the title rather than a second heading (`docs/records.md`, "Field and choice descriptions"). A described choice chip carries its sentence as a tooltip. Relation chips should do that and nothing denser.

## Requirement adjustments

**A1. "Require" is an authoring gate for new durable labels, and a warning everywhere else.** Return on a label the catalog has never seen, that config does not list, and that is not reserved, does not insert while the meaning is empty. The footer reads `Type what it means · ⌃M to leave it undescribed`. `Ctrl+M` inserts and records an explicit empty meaning so the card does not ask again; the manager still lists it under "Needs a meaning." Known labels, including a configured label with zero uses, insert immediately. Their row shows the amber line until a sentence exists. Hand-edited LINKS lines are not blocked. The next `bob relations` and the manager show the debt. This matches album fields: `field.add` refuses a missing description, and a legacy gap warns without holding the album.

**A2. One-offs, mentions, and chain labels are outside the debt.** `~note:id||label` stores the label and hides it. That label is the note. It does not prompt, and it does not count as undescribed while it stays hidden. Unhiding it later, with no meaning, adds it to the warning set, because it has become vocabulary. `💬 mentions` never enters the catalog (§19). `recurred from` and `recurred to` carry a builtin sentence, `meaning_source: builtin`, and do not count as undescribed. A journal meaning can override the builtin; the default does not require a vault write.

**A3. The field is `meaning`.** User-facing copy can say "what it means." It should not add a heading that says "Description," because the capture panel and the task struct already use that word for the task text. The command is `bob relations meaning`. The journal kind is `relation_label.meaning`.

**A4. Display is a subtitle and a tooltip, never a second line on the chip and never text in the note.** The label remains the scan target. The effect keeps its color: cancel tint, complete tint, the move capsule. The meaning is italic, one line, ellipsis in the row, full text in the selected slot and in tooltips. A free cancel or complete (`cancels_source` or `completes_source` without `moves_dependents`) may paint a quiet `frees` capsule. That is paint over flags bob already sends. It is how `obsoleted by` and `superseded by` differ before the eye reaches the sentence.

**A5. The sentence does not change behavior.** Cancel, complete, merge, successor, and move-or-free stay in config. Rename still does not close anything. A meaning that contradicts the effect is a copy bug, not a policy change. `bob relations` can warn when a configured label's meaning is missing; it must not warn by turning the effect off.

**A6. Backfill is a reviewed journal write, not a LINKS rewrite.** The sentences below are proposals. The two cancel sentences are copied from the doc and the chezmoi comment. The others are drafts from documented effects, and the three complete labels need Bryan's confirmation because the code does not distinguish them. Nothing in this research writes the vault.

**A7. Length and shape match album sentences.** One plain-text line, present tense, 1–140 characters, aim at 100 or fewer. No newlines, no control characters. Punctuation that a label forbids (`(`, `)`, quotes) is allowed, because the meaning is not parsed as a LINKS span. The writer trims and collapses internal space. Over 140 is refused at `bob relations meaning` and in the card. Empty is not a meaning; explicit clear is the opt-out.

## Recommended design

### Store

One new journal event, same file, same fold, same lock as hide and rename:

```json
{
  "v": 1,
  "ts": "2026-12-23T22:00:00-05:00",
  "host": "athena",
  "kind": "relation_label.meaning",
  "key": "obsoleted by",
  "name": "obsoleted by",
  "meaning": "T makes S unnecessary, so tasks waiting on S are freed.",
  "via": "bob-cli"
}
```

`meaning: null` is the explicit undescribed mark (`Ctrl+M`, or `bob relations meaning LABEL --clear`). Absence of any event is a legacy gap. Both show "Needs a meaning." Only a brand-new durable label re-asks, and only at the moment it is coined.

Fold: last writer wins per key. Rename moves the meaning with the hidden state unless the target key already has an explicit meaning, including an explicit null. The preview says which sentence survives. A one-off hide does not write a meaning.

Builtin chain sentences live in code, not the journal:

| Label | Builtin meaning |
| --- | --- |
| `recurred from` | This occurrence continues the previous one. Bob writes it, and it closes nothing. |
| `recurred to` | The next occurrence continues this one. Bob writes it, and it closes nothing. |

### Command

`bob relations meaning` sits between `list` and `rename`.

```text
bob relations meaning LABEL                 Show the sentence, or say it needs one
bob relations meaning LABEL TEXT            Set it
bob relations meaning LABEL -c / --clear    Explicit undescribed
```

`-b/--bob-dir` and `-f/--format` match the other writers. Human output is one line, with the undo command when a sentence changes: `🪢 “obsoleted by” means “…” · undo: bob relations meaning "obsoleted by" --clear`. JSON is `{schema_version, ok, key, name, meaning, meaning_source}` with `meaning` null when cleared. Refusals reuse `invalid_label`, `unknown_label` (unless the text is a set, which may introduce a zero-use key the way `hide --allow-unused` does), `unchanged`, and `lock_busy`. A set on a label the catalog has not seen is allowed: that is how a configured zero-use label gets its sentence before the first link.

`bob relations list` rows gain, additively:

| Field | When |
| --- | --- |
| `meaning` | A non-empty sentence exists. Omitted otherwise. |
| `meaning_source` | `journal` or `builtin`. Omitted when there is no sentence. |
| `meaning_skipped` | Explicit null. Omitted when false. |

The human row puts the sentence in dim type under the name. Undescribed visible labels, chain labels excluded, increment `counts.undescribed`. Hidden one-offs do not.

### Capture and the card

`capture-complete` relation-label rows carry the same three fields. zsh appends the sentence after the effect clause and truncates the menu text. The JSON sentence stays whole.

On the Mac card and the Obsidian stage:

- A described row is the label, then the italic sentence, then the inverse and the capsules.
- The selected slot is the live sentence, then the meaning, then the effect message in its existing tint. The meaning does not replace `relation_cancel.message` or `relation_complete.message`.
- A known undescribed row uses an amber italic `Needs a meaning` in that same slot. Return still inserts.
- A new durable label with an empty field does not insert. `Ctrl+M` opts out. Escape returns to the label without writing.
- `Ctrl+M` on an existing row opens the meaning field, prefilled. Return saves through bob. The chord is active only inside the relation card and the relation-label stage.
- Direction flip keeps the stored label's sentence. It does not rewrite it.

The meaning is written after the capture or the stage commit succeeds, the same moment a `||` hide is appended. A failed append warns with the retry command and leaves the link in place. A dry run previews the sentence and writes nothing.

### What each client paints

Clients render `meaning` and do not compose one. The chip tooltip is `‹label› — ‹meaning›`. An inverse chip's tooltip is `Inverse of ‹stored label›. ‹meaning›`. A missing meaning leaves the tooltip as it is today. The LINKS line bytes do not change, so this is not a vault migration and not a rename.

### Backfill to approve before anyone writes it

Every sentence is under 100 characters. "Documented" means the words are already in §17 or the chezmoi comment. "Draft" means I wrote them from the documented effect and Bryan should edit them before they are stored.

| Label | Sentence | Chars | Standing |
| --- | --- | --- | --- |
| `superseded by` | T replaces S, so tasks waiting on S now wait on T. | 50 | Documented |
| `obsoleted by` | T makes S unnecessary, so tasks waiting on S are freed. | 55 | Documented |
| `duplicate of` | S is the same work as T, so S is dropped and its waiters move to T. | 67 | Draft |
| `implemented by` | T is the work that carries S out, so S is done and its waiters move to T. | 73 | Draft |
| `verified by` | T is the check that S passed, so S is done and its waiters move to T. | 69 | Draft |
| `extended by` | T continues S, so S is done and its waiters move to T. | 54 | Draft |
| `merged into` | S is folded into T, its notes move, and S is cancelled. | 55 | Draft |
| `starts after` | Offer S once T is parked or done. This never blocks S. | 54 | Draft, from the successor rule |
| `inspired by` | S exists because of T. Neither task closes. | 43 | Draft; highlights use it as an inert link |
| `notes from` | S holds the notes for event T. Neither task closes. | 51 | Draft; `bob ref meet` writes it |
| `idea for` | S is an idea for T. Neither task closes. | 40 | Draft; one historical edge |

`recurred from` / `recurred to` use the builtin sentences above and are not part of the journal backfill.

Write S and T in the sentence the way the label is read: "S ‹label› T." Do not restate the label. Do not stop at "cancels" or "completes"; the capsule already says that. Say which neighbor loses.

### Sequencing

One effort, three layers, bob-cli first.

1. **Journal, command, list, and `capture-complete`.** Additive JSON. Vectors in `tests/fixtures/relation_labels/vectors.json`. Docs in `docs/task-relations.md` §16 as RV11, plus the CLI reference. Backfill lands here only after the sentences above are accepted, as journal events under bob's lock, not as edits to task lines.
2. **Paint.** Mac relation card, Obsidian stage, chip tooltips, and the Relation labels manager. Each client decodes `meaning` if present. Mac follows that repo's macOS CI check.
3. **The ask.** The new-durable-label gate and `Ctrl+M`, in the card and the stage. It depends on layer 1 existing, and it is a small addition once the field is real. Ship it in the same effort so "start requiring" is true when the work lands, not in a follow-up that can slip.

A decision record should be accepted with the plan: relation-label meanings are journal metadata, shown by clients, required when a durable label is coined, and never an effect. It cites `decisions:album-fields-carry-descriptions`, `decisions:relation-label-prefs-live-in-per-host-journal`, and `decisions:relation-label-hide-is-suggestions-only`. The plan writes it through the memory-write path. This report does not.

### Docs and help

`docs/task-relations.md` §16 gains RV11 (words, event, fold, list fields, card, what is exempt). §17's choosing paragraph stays, and it points at the shown meaning as the same sentence. `bob relations --help` gains `meaning`. Plugin and Mac capture references describe the italic line, the tooltip, and `Ctrl+M` inside the stage only. No README change. No `Cargo.toml` or changelog edit; the release train owns those. The JSON growth is additive, so it is not a `!` break. A bob that emits `meaning` beside an older Mac simply has the field ignored.

## Governing decisions

- `decisions:album-fields-carry-descriptions` — new authored items carry one sentence; legacy gaps warn; prose is not behavior. The relation gate copies this.
- `decisions:album-choices-carry-descriptions` — the quiet definition under a label, and the tooltip on a chip.
- `decisions:relation-label-prefs-live-in-per-host-journal` — the file, the fold, and bob as the only writer. Meaning is one more event kind.
- `decisions:relation-label-hide-is-suggestions-only` — one-offs and hidden labels stay usable. Meaning debt follows visibility, not history.
- `decisions:relation-label-rename-rewrites-history` — rename moves explicit state unless the target already has it. Meaning uses that rule and does not rewrite a new span.
- `decisions:relation-equals-alias-and-flips` — a flip does not invent the opposite sentence.
- `decisions:relation-card-tab-accepts-ctrl-d-hides` — the card's keys stay local. `Ctrl+M` joins that set inside the card only.
- `decisions:mac-capture-is-a-thin-client` — the sentence is a bob field. The app paints it.

## What this report does not decide

The exact wording of `implemented by`, `verified by`, and `extended by` is a copy choice, not a code choice. The recommended design works with whatever sentences replace the drafts. The plan should hold the journal backfill until those three are confirmed. The cancel pair can be stored as written.
