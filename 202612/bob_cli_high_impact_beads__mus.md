# bob-cli: highest-impact task beads to work next (research.61.mus)

Scope: the bob-cli project's ready task beads (484 open/ready/in-progress tasks
surveyed 2026-12-16; 16 in-progress items are active epic phases, not task beads).
Method: `sase bead list -t task -s ready/open/in_progress -f json`, ranked by
release-train blockage, vault/data integrity, daily-workflow reliability, and
corroboration count (`plus_one_count`). Bead bodies read with
`sase bead read <id> -r "..."` (audited). Governing decision consulted:
`decisions:bob-cli-releases-ride-a-daily-train` (ship only after full CI on the
exact SHA; at most one version per New York day; agents never touch
`Cargo.toml`/CHANGELOG). No peer report was opened or read.

## Recommended epic (7 phases, sequential, small/medium only)

Work in this order. Each phase fixes one bead, runs its bead-stated verification,
then the epic lander re-verifies and closes. Total scope is 5 small + 2 medium,
deliberately bounded so the round lands.

### 1. bob-cli-tf — `just check` clippy gate fails (collapsible_if) — ci / small / +6

Blocks everything downstream: `just check` exits 101 at the clippy stage, so tests
never run. Three sites from 07aef50cf: `clip_placement.rs:489`,
`pomodoro_close.rs:368` and `:385`. Six independent landers reproduced on clean
master (Nov–Dec 2026). Fix is mechanical (collapse the nested ifs / satisfy the
lint), then `just check` must get past clippy. Do this first because phases 2–4
cannot be verified while the gate is red.

### 2. bob-cli-ul — pandoc 3.1.3 rejects `commonmark_x+alerts` (24 tests red) — ci / medium / +5

Every `just check` on apollo fails the same 24 nodes (23 lib + 1 CLI snapshot /
meeting / ref) with pandoc exit 23: `The extension alerts is not supported for
commonmark_x`. Host pandoc is 3.1.3, predating the `alerts` extension; the strings
came from 617149f8. This both hides real regressions and is a runtime defect
(real `bob ref create` / meeting filing on old pandoc fails the same way).
Remediation per bead: probe `pandoc --list-extensions=commonmark_x` once and drop
`+alerts` with the existing callout fallback when missing, or declare/check a
minimum pandoc version and upgrade hosts. Verify with the bead's nodes plus one
real `bob ref create` on the old-pandoc path.

### 3. bob-cli-hs — stale README contract-table SHA256 after schema 16 — ci / small / +6

`just docs-check` fails only
`test_readme_table_matches_original_contract_index_snapshot` (actual
96a429d5…, expected fedc20a0…): commit 81e0d0c2 moved the freshness contract row
from JSON schema 15 to 16 but left the frozen digest. Six corroborations; closed
once as obsolete, reopened by clean-base reproduction. Fix per bead: replace the
obsolete migration snapshot assertion with a current registry/generated-table
invariant, or deliberately update the baseline with a note on why a fixed hash
still helps. Verify with the focused contracts suite + docs gate. Read
`sase/memory/docs.md` (via `sase memory read`) before touching docs.

### 4. bob-cli-fo — capture token coverage docs-check — ci / small / +4 (+1 reopen)

`test_every_capture_token_has_a_literal_query_at_its_heading` fails: token-index
rows in `docs/reference/capture-syntax.md` lack literal queries in
`docs/_meta/search_smoke.yml`. The original four spellings were fixed; the Dec 3
recurrence adds `/query` and `//query` slash-picker grammar (active epic
bob-cli-ly area — coordinate, do not duplicate tk.1's revert ownership). Small,
docs-only, keeps the capture grammar contract honest. Verify with the
capture-token coverage test + full docs gate.

### 5. bob-cli-cd — vault git tracks deployed plugin files — bug / small / +5

`bob-articles` was fixed (ignore block + untrack + redeploy), but the same
hand-maintained custom-plugin ignore block missed `bob-emoji`: three post-close
+1s (Nov 12–27, athena + apollo) show `git ls-files .obsidian/plugins/bob-emoji`
listing 4 tracked files while `git check-ignore` matches nothing, and
`bob plugins sync/list` warn `vault_ignore status=tracked`. Fix the class, not
one entry: generalize the ignore/deploy check so the next plugin cannot repeat
this (bead suggests the hand-maintained block is the root cause), untrack the
deployed files, redeploy per host. Verify with `git check-ignore -v`,
`git ls-files`, and `bob plugins sync --dry-run` clean on athena/apollo.

### 6. bob-cli-y4 — plugin-run commands read a note as empty mid-save — bug / medium / fresh Dec 14

Obsidian saves in place (empty + rewrite, ~12 ms gap); a bob command reading in
the gap acts on an empty note. `src/native/saved_note.rs` (2b25178d) already
fixes this but only `bob prose` (except `adopt`) and `bob props show` use it;
`bob props update` (`cli.rs:756, :824`) and the other single-note commands
plugins run still read directly. Repro in bead: empty/restore `post.md` mid-run
→ spurious `frontmatter fingerprint does not match expect`. Fails loudly (retry,
not data loss) but costs spurious keystroke failures. Scope is bounded: route
each plugin-invoked single-note command's first read through `saved_note`;
leave whole-vault walks alone; preserve re-read-under-lock semantics (real
change still noticed; truly-empty note costs ≤150 ms). Coordinate with the
in-progress `bob-cli-z0` snapshots epic (all 16 phases closed, land pending) —
different mechanism, but adjacent files.

### 7. bob-cli-3w — stage-ranker 16 ms perf assertion flakes under parallel load — flake / small / +36

The most-corroborated open bead in the project: 36 +1s, two close/reopen cycles,
failing at 16–30 ms in full `npm test` while isolated runs pass (~9–14 ms).
Wall-clock gate under parallel load. Fix the gate, not the ranker: isolate from
parallel-load noise (dedicated worker / serial lane), measure CPU work instead of
wall time, or re-budget with justification from the isolated distribution.
Verify with repeated full-suite runs plus isolated runs. On success, apply the
same pattern to the sibling wall-clock flakes (bob-cli-m1 +13, bob-cli-ej +11,
bob-cli-gz +6, bob-cli-gd +5) only if trivial; otherwise file notes and leave
them for the next round.

## Explicitly deferred (next round, with reason)

- `bob-cli-gc` (bug/large): Capture `!` close 95–220 ms vs §12.7 70 ms budget at
  vault scale. Real core-loop perf debt, but large + investigative; needs its own
  perf epic after CI is green so measurements are trustworthy.
- `bob-cli-gy` (bug/large): SASE plan archives leak into `~/bob/sdd/plans/` via
  `/sase_git_commit` from the vault. Recurring vault pollution; fix spans
  `~/bob/AGENTS.md` + stitch behavior — separate cross-repo coordination.
- `bob-cli-jj` (bug/large): unattended `bob task reconcile` mails
  daily-note-missing / vault-changed stops. Needs a policy decision (non-failure
  vs retry vs keep mailing); ask before changing cron/mail semantics.
- `bob-cli-kn` (bug/medium, +1): task-wikilink cold-index unchunked 20–28 ms
  tail. Genuine picker jank; natural follow-up to phase 7's timing-gate work.
- `bob-cli-fz` (flake/large, +12), `bob-cli-ej` (+11), `bob-cli-m1` (+13):
  Chromium-hang/orphan and sibling wall-clock gates. Apply phase-7 pattern next.
- `bob-cli-cv` / `bob-cli-ei` / `bob-cli-l1` (SASE runner/landing infra):
  finalization discards edits, stranded edits, staged-monitor stale-tree deploys.
  High leverage for agent velocity but a different blast radius — separate SASE
  infra epic, not this product round.
- `bob-cli-vh` (ci/small, +4): property-editor write-safety failure. The
  2026-12-12 note says it looks fixed (passes at 2366b3bb); lander should
  re-verify first and close if green rather than scheduling work.
- Active-epic overlap avoided: `bob-cli-z0` (snapshots, land pending),
  `bob-cli-9k/.8` (pomodoro homes), `bob-cli-bj` (relation vocab),
  `bob-cli-qq/ms/no` etc. are in-progress plans/phases — none of the 7 phases
  above touches their scope.

## Epic shape for the planner

One epic, 7 sequential phases in the order above (tf → ul → hs → fo → cd →
y4 → 3w). Phase sizes: S, M, S, S, S, M, S. Lander responsibility: re-run each
bead's stated verification on the epic tree (`just check` past clippy for
1–2; docs gate for 3–4; vault git + plugin sync checks for 5; mid-save repro
for 6; repeated full + isolated suite for 7) and close with
`sase bead close <id> --note "<what was verified>"`. If any phase finds its
bead already green (notably vh-class recurrences), close as verified-obsolete
with evidence rather than writing code.
