#!/usr/bin/env bash
# End-to-end walk of line-owned `%c` (epic bob-cli-sr) against a throwaway
# vault and a scripted clipboard. It never reads your real clipboard or vault.
#
#   BOB=/path/to/bob ./clip_e2e.sh          # summary only
#   BOB=/path/to/bob VERBOSE=1 ./clip_e2e.sh # also print each vault diff
#
# Exit status is the number of failed checks.
set -u
BOB=${BOB:-bob}
W=$(mktemp -d /tmp/clip-e2e.XXXXXX)
V=$W/vault
FAILS=0
CLIP_LINE='thread panicked at src/parser.rs:42'

mkvault() {
  rm -rf "$V"
  mkdir -p "$V/2026" "$V/eat" "$V/.obsidian/plugins/obsidian-tasks-plugin"
  printf '%s\n' '{"globalFilter":"#task","statusSettings":{"coreStatuses":[{"symbol":" ","name":"Ready","type":"TODO"},{"symbol":"x","name":"Done","type":"DONE"}],"customStatuses":[{"symbol":"*","name":"Next","type":"ON_HOLD"},{"symbol":"/","name":"In Progress","type":"IN_PROGRESS"}]}}' \
    >"$V/.obsidian/plugins/obsidian-tasks-plugin/data.json"
  printf '## Tasks\n\n- [ ] #task Track gap time [created::2026-09-20] ^gap-time\n  - existing note\n- [*] #task Add support for `x` syntax [created::2026-09-26] ^capture-stop\n' >"$V/bob.md"
  printf '# Work\n## Tasks\n' >"$V/work.md"
  printf -- '---\ntype: "[[area]]"\n---\n# Dev\n' >"$V/dev.md"
  printf -- '---\ntype: "[[area]]"\n---\n# Cash\n' >"$V/cash.md"
  printf -- '---\ntype: [[area]]\n---\n\n# Body\n' >"$V/body.md"
  printf -- '---\nparent: "[[dev]]"\ntype: "[[notebook]]"\nsummary: Tools.\n---\n\n# Developer tools\n\n## Git\n\n- Existing note [created::2026-07-14] ^existing\n' >"$V/dev_tools.md"
  printf -- '---\ntype: [[album]]\nparent: "[[body]]"\nsummary: Places to eat.\nrecord:\n  noun: restaurant\n  label: Restaurant\n  dated_notes: true\n  fields:\n    status:\n      required: true\n      values: {to_try: To try, liked: Liked}\n    category: {required: true}\n---\n\n# Restaurants\n' >"$V/eat.md"
  printf -- '---\ntitle: Ninja Sushi\ntype: "[[restaurant]]"\ncreated: 2025-01-01 12:00\nstatus: to_try\ncategory: Sushi\n---\n## Notes\n- 2025-01-02: First visit.\n' >"$V/eat/ninja_sushi.md"
  printf '## Pomodoros\n\n- [ ] (**0920-0950** [t:: 30m]) — CAPTURE\n\t- [[bob#^capture-stop]]\n' >"$V/2026/20260928.md"
  (cd "$V" && git init -q && git add -A && git -c user.name=e2e -c user.email=e2e@example.invalid commit -qm init)
  rm -f "$W/sentinel"
}

# Scripted clipboard: live value from clipboard.txt, history from history.json.
printf '#!/bin/sh\ntouch %s/sentinel\ncat %s/clipboard.txt\n' "$W" "$W" >"$W/clip.sh"
printf '#!/bin/sh\ncat %s/history.json\n' "$W" >"$W/hist.sh"
chmod +x "$W/clip.sh" "$W/hist.sh"
printf '%s\n' "$CLIP_LINE" >"$W/clipboard.txt"
printf '["%s","RUST_BACKTRACE=1 cargo test parser","https://ci.example.com/runs/991"]' "$CLIP_LINE" >"$W/history.json"

b() {
  env -u DISPLAY -u WAYLAND_DISPLAY -u TMUX NO_COLOR=1 \
    BOB_DIR="$V" BOB_CONFIG_FILE="$W/no-config.yaml" BOB_NOW="2026-09-28 09:37:00" \
    BOB_REF_JOBS_KICK=off BOB_GMAIL_KICK=off \
    BOB_CLIPBOARD_CMD="$W/clip.sh" BOB_CLIPBOARD_HISTORY_CMD="$W/hist.sh" \
    "$BOB" "$@"
}
pass() { printf '  \033[32mPASS\033[0m %s\n' "$1"; }
fail() { printf '  \033[31mFAIL\033[0m %s\n' "$1"; FAILS=$((FAILS + 1)); }
diffv() { (cd "$V" && git add -A -N . && git diff --no-color -U1 | grep -E '^[+-]' | grep -vE '^(\+\+\+|---) '); }

# accept NAME DRAFT EXPECTED_LINE: dry-run and commit succeed, and the vault
# gains EXPECTED_LINE (exact text, leading tabs/spaces included).
accept() {
  mkvault
  if ! b capture --dry-run -- "$2" >"$W/dry.txt" 2>&1; then
    fail "$1 (dry-run refused: $(tail -1 "$W/dry.txt"))"; return
  fi
  if ! b capture -- "$2" >/dev/null 2>&1; then fail "$1 (commit refused)"; return; fi
  if diffv | grep -qF -- "+$3"; then pass "$1"; else fail "$1 (expected line not written: $3)"; fi
  [ -n "${VERBOSE:-}" ] && diffv | sed 's/^/      /'
}

# refuse NAME DRAFT CODE: refused with CODE, nothing written, clipboard never run.
refuse() {
  mkvault
  local code
  code=$(b capture --dry-run -f json -- "$2" 2>/dev/null |
    python3 -c 'import json,sys; print(json.load(sys.stdin).get("code"))' 2>/dev/null)
  if [ "$code" = "$3" ] && [ ! -e "$W/sentinel" ]; then pass "$1 → $3"
  else fail "$1 (code=$code, clipboard read=$([ -e "$W/sentinel" ] && echo yes || echo no))"; fi
}

T=$'\t'
echo "Placement (each %c lands under its own line)"
accept "screenshot draft: requirement on an existing task" $'@bob+gap-time\n- [ ] Fix issue %c' "    - $CLIP_LINE"
accept "new task, parent line" '@work Fix flaky parser %c' "${T}- $CLIP_LINE"
accept "child note (grammar-41 change)" $'@work Fix flaky parser\n- repro steps %c' "${T}${T}- $CLIP_LINE"
accept "slot replaces the bullet" $'@work Fix flaky parser\n- context:\n- %c' "${T}- $CLIP_LINE"
accept "existing-task header plus bullets" $'@bob+gap-time %c\n- saw it again' "  - $CLIP_LINE"
accept "drawer title" $'@bob+gap-time\n- **Future Work** %c' "    - $CLIP_LINE"
accept "two sites, %c3 history" $'@work Fix flaky parser %c\n- CI evidence %c3' "${T}${T}- https://ci.example.com/runs/991"
accept "non-close link note" $'@bob:gap-time %c\n- seen in review' "  - $CLIP_LINE"
accept "notebook note" '@dev_tools Rebase gotcha %c' "${T}- $CLIP_LINE"
accept "project ## Tasks row" $'@cash^taxes@ Taxes 2026\n- File federal return %c' "${T}- $CLIP_LINE"
accept "project bold section (KNOWN BUG: one tab too deep)" $'@cash^taxes@ Taxes 2026\n- **Research** %c' "- $CLIP_LINE"
accept "Work Log entry while closing" 'x Fixed the parser panic %c' "${T}${T}${T}- $CLIP_LINE"
accept "bare x %c logs each clip line" 'x %c' "${T}${T}- $CLIP_LINE"
accept "record update note" $'@eat/ninja_sushi\n- Spicy tuna was great %c' "  - $CLIP_LINE"
accept "record bold section" $'@eat/ninja_sushi\n- **Photos** %c' "- $CLIP_LINE"

echo "Refusals (refused before the clipboard is read)"
refuse "same line twice" $'@work Fix parser\n- note %c %c' "duplicate_capture_marker"
refuse "list header" $'@dev %c\n- a' "list_header_marker"
refuse "requirement with no text" $'@work Fix parser\n- [ ] %c' "empty_requirement"
refuse "slot with children" $'@work Fix parser\n- %c\n  - child' "slot_with_children"
refuse "project parent line" '@cash^taxes@ Taxes 2026 %c' "invalid_project_note"
refuse "split operator" '=/ %c' "invalid_pomodoro_split"

echo "Contracts"
D=$'@bob+gap-time\n- [ ] Fix issue %c'
mkvault
st=$(b capture --dry-run --no-clip -f json -- "$D" | python3 -c 'import json,sys; print(json.load(sys.stdin)["clips"][0]["clip"]["status"])')
[ "$st" = not_read ] && [ ! -e "$W/sentinel" ] && pass "--no-clip dry run reports not_read" || fail "--no-clip dry run ($st)"
code=$(b capture --no-clip -f json -- "$D" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("code"))')
[ "$code" = clip_not_read ] && pass "--no-clip real run refuses clip_not_read" || fail "--no-clip real run ($code)"
anchor=$(b capture-parse -f json -- "$D" | python3 -c 'import json,sys; print([s["anchor"]["kind"] for s in json.load(sys.stdin)["spans"] if s.get("directive")=="clip"])')
[ "$anchor" = "['requirement']" ] && pass "capture-parse anchors the clip to the requirement" || fail "capture-parse anchor ($anchor)"
M=$'@work Fix\n- [ ] %'
menu=$(b capture-complete -b "$V" -c "$(printf '%s' "$M" | wc -c)" -f json -- "$M" | python3 -c 'import json,sys; print([r.get("disabled_reason") for r in json.load(sys.stdin)["candidates"] if r.get("token")=="%c"][0])')
[ "$menu" = "a requirement needs its own text" ] && pass "% menu dims Clip with the commit's sentence" || fail "% menu row ($menu)"
H=$(b capture --dry-run -f json -- "$D" | python3 -c 'import json,sys; print(json.load(sys.stdin)["clip_sha256"])')
printf 'a different clipboard\n' >"$W/clipboard.txt"
code=$(b capture -f json --expect-clip-sha256 "$H" -- "$D" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("code"))')
[ "$code" = clip_changed ] && [ -z "$(cd "$V" && git status --porcelain)" ] &&
  pass "stale clipboard refuses clip_changed and writes nothing" || fail "stale clipboard ($code)"
printf '%s\n' "$CLIP_LINE" >"$W/clipboard.txt"
b capture -f json --expect-clip-sha256 "$H" -- "$D" >/dev/null && pass "matching digest commits" || fail "matching digest"

echo "Done: $FAILS failed. Scratch dir: $W"
exit "$FAILS"
