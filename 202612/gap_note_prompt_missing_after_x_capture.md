# Why didn't `x=` ask for a Gap Note?

**Date:** 2026-12-03
**Question:** Two `x=` captures this morning each left a 30m gap, but neither prompted for a Gap Note. Is the implementation wrong, is something misconfigured, or is the expectation wrong?
**Scope:** today's daily note `2026/20261203.md` (vault commits `88b8d55a9`, `535de629d`), bob-cli `1b566fd6`, bob-mac-capture `22e0d5e2`, and the `bob` and Bob Mac Capture builds installed on the Mac.
**Governing decisions:** `decisions:gap-notes-are-pin-keyed-annotations`, `decisions:mac-capture-is-a-thin-client`.

---

## Bottom line

> **You expected the right thing, and your config is fine. `bob` sent the prompt both times, but Bob Mac Capture couldn't read it, so it dropped the prompt without telling you.**

| Question | Answer |
| --- | --- |
| Should an `x=` capture prompt? | **Yes.** In the contract (`docs/gap-notes.md` § Offer rule), an `x=` record that isn't placed with `~` offers the gap that ends where the record starts, if that gap is at least `gaps.note_prompt` minutes long. |
| Is the config wrong? | **No.** Neither machine's `~/.config/bob/config.yml` has a `gaps:` key, so the threshold is the default 15m. Both gaps were 30m. |
| Is `bob` wrong? | **No.** Replaying both captures returns a correct 30m offer each time (§2). |
| Is Bob Mac Capture wrong? | **Yes.** Its decoder requires a `running` field that `bob` leaves out. The decode fails, a `try?` hides the error, and the panel closes as if `bob` had sent no offer (§3). |
| How widespread is it? | **Every offer.** An offer's `before` session is never running, so `bob` always omits its `running` field. Mac Capture therefore can't show the card after any start, `x=`, or late close. The Obsidian card is not affected. |

Tracked as **`bead:bob-cli-tp`** (small; the root cause is known).

---

## 1. What happened this morning

```text
06:25 ████ PLAN ████ 06:55 ┄┄┄┄┄ 30m gap ┄┄┄┄┄ 07:25 █FIX█ 07:30 ┄┄┄┄┄ 30m gap ┄┄┄┄┄ 08:00 █CHORE█ 08:05 █FIX█ 08:10
                                    ▲ gap 1    ▲ x= at ~07:29             ▲ gap 2    ▲ x= at ~08:03
```

Each `x=` record starts right where a 30m gap ends, so each should have offered that gap.

| Capture (vault sync) | Row written | Gap it settled | `bob`'s offer (replayed) | Card shown? |
| --- | --- | --- | --- | --- |
| `x=` at 07:29:22 | FIX `0725-0730` | 06:55–07:25 · 30m | ✅ `2026-12-03@0655` | ❌ |
| `x=` at 08:03:18 | CHORE `0800-0805` | 07:30–08:00 · 30m | ✅ `2026-12-03@0730` | ❌ |

`bob gaps` agrees right now: `1h 00m in 3 gaps · ◦ 0 of 2 noted`. Both 30m gaps are marked `noteworthy: true`, and neither has a note.

## 2. `bob` did its job

I replayed each capture with `BOB_NOW` against a copy of the vault from just before the write (Markdown files only). I used `x=fix1=!` at 07:29 and `x=chore1=!` at 08:03, and the rows they wrote match your vault exactly. I don't know your exact keystrokes, but any `x=` record without a `~` placement goes through the same offer path. Each replay returned an offer:

```json
"gap_note": { "threshold_minutes": 15, "offer": {
  "key": "2026-12-03@0655", "start": "06:55", "end": "07:25", "minutes": 30, "fill": "x=~0655",
  "before": { "name": "PLAN", "start": "06:25", "end": "06:55", "clock": "worked" },
  "after":  { "name": "FIX",  "start": "07:25", "end": "07:30", "clock": "worked" },
  "display": { "kicker": "GAP · 06:55–07:25 · 30m", "prompt": "What filled it?", … } } }
```

Both Mac builds were new enough. The Mac's `bob` was built today at 07:01 and includes `bob gaps offer`. The Mac Capture build was installed at 07:38 (the app restarted at 07:38:59) and contains the Gap Note card, which first shipped in Mac commit `6671b3aa` on 2026-12-02. So the 08:03 capture ran on a build that has the card.

## 3. Where the offer got lost

```mermaid
---
title: "Where did the Gap Note card go?"
accTitle: "Gap Note offer lost in Mac Capture"
accDescr: "bob computes a correct Gap Note offer after an x= capture, but Mac Capture fails to decode it, treats it as no offer, and hides the panel."
config:
  sequence:
    actorMargin: 30
    width: 120
    messageMargin: 30
---
sequenceDiagram
  autonumber
  participant U as You
  participant M as Mac Capture
  participant B as bob CLI
  U->>M: Submit x=… at 07:29
  M->>B: bob capture -f json
  B->>B: Record FIX 07:25–07:30<br/>30m gap 06:55–07:25 found
  B-->>M: gap_note.offer ✓<br/>beads omit "running"
  M->>M: Decode FAILS:<br/>"running" key missing
  Note over M: try? swallows the error<br/>→ "no offer" → no card
  M-->>U: Panel hides as usual
```

*`bob` produces the offer (steps 3–4). Mac Capture fails to decode it (step 5), treats the failure as "no offer", and closes the panel (step 6).*

The cause is one field that the two sides disagree about:

| Side | Code | Behavior |
| --- | --- | --- |
| **bob** (sender) | `src/native/gap_notes/offer.rs`, `OfferBead`: `#[serde(skip_serializing_if = "std::ops::Not::not")] running: bool` | Omits `running` when it's false. The contract example in `docs/gap-notes.md` and bob's own conformance vectors omit it too. |
| **Mac Capture** (receiver) | `Sources/CaptureCore/GapNoteModels.swift`, `CaptureGapNoteBead`: `public let running: Bool` | Swift's generated decoder requires `running`, so a missing key throws `keyNotFound`. |
| **Mac Capture** (swallow) | `Sources/CaptureCore/CaptureModels.swift:6418`: `gapNote = (try? container.decodeIfPresent(…)) ?? nil` | The error becomes `nil`, `presentGapNoteOffer(nil)` returns `false`, and the panel hides normally. |

**Proof.** I compiled Mac Capture's own Gap Note model structs with Swift 6.3.2 on the Mac and decoded the real payloads with them:

| Payload | Result |
| --- | --- |
| Real 07:29 offer from `bob` | ❌ `keyNotFound: 'running'` at `offer.before`, so the app gets `nil` |
| Real 08:03 offer from `bob` | ❌ same |
| 07:29 offer with `"running": false` added to both sessions | ✅ decodes, and the card would show |

**Why tests didn't catch it.** The Mac fixture in `Tests/CaptureCoreTests/GapNoteSessionTests.swift:10` is hand-written and includes `"running":false` on the `before` session, which real `bob` never sends. `decisions:mac-capture-is-a-thin-client` says the app must decode additive fields tolerantly so it keeps working as `bob`'s output grows. This required `Bool` breaks that rule.

## 4. Fix

1. **Mac Capture (the fix, `bead:bob-cli-tp`).** Give `CaptureGapNoteBead` a custom `init(from:)` that reads `running` with `decodeIfPresent(Bool.self, forKey: .running) ?? false`. Add a regression test that decodes a `bob`-shaped offer with `running` missing, for example the example in `docs/gap-notes.md`. The change is gated on macOS CI.
2. **Stop hiding the error.** Log a `gap_note` decode failure instead of silently turning it into `nil`. That way the next mismatch with `bob` shows up the first day instead of looking like "no prompt".
3. **Don't change `bob`.** Leaving out `running` matches its documented contract and its own test vectors, and the Obsidian client already handles it correctly.

## 5. Meanwhile: note today's two gaps by hand

```sh
bob gaps note -a 0655 -- "<what filled 06:55–07:25>"
bob gaps note -a 0730 -- "<what filled 07:30–08:00>"
bob gaps -u        # lists any other unnoted gaps of 15m or more
```
