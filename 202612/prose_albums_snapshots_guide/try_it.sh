#!/usr/bin/env bash
# Build a throwaway vault holding the example from prose_albums_snapshots_guide.md.
# It never touches ~/bob. Usage: ./try_it.sh [NEW_DIRECTORY]
set -euo pipefail
root=${1:-$(mktemp -d /tmp/bread-vault.XXXXXX)}
[ -e "$root/vault" ] && { echo "$root/vault already exists" >&2; exit 1; }
mkdir -p "$root/vault" "$root/home"
root=$(cd "$root" && pwd)
export BOB_DIR=$root/vault BOB_CONFIG_FILE=$root/home/none.yml BOB_REF_JOBS_KICK=off \
  BOB_VAULT_SYNC_LOCK_FILE=$root/home/sync.lock BOB_VAULT_SYNC_NOTIFY=0 XDG_STATE_HOME=$root/home/state
cd "$BOB_DIR"

printf '# Type\n' >type.md
printf -- '---\ntype: "[[area]]"\nparent: "[[type]]"\n---\n\n# Body\n\n# Tasks\n' >body.md
printf -- '---\ntype: "[[area]]"\nparent: "[[body]]"\n---\n\n# Blog\n\n# Tasks\n' >blog.md
cat >bread_post.md <<'MD'
---
parent: "[[blog]]"
type: "[[prose]]"
title: What Bread Taught Me
summary: Three lessons from a year of bad loaves.
created: 2026-12-01T09:00:00-05:00
---

My first loaf could have stopped a door. I kept it on the shelf for a week as a warning,
next to the book that had promised me an easy win.

## The Starter

A starter is flour, water, and patience. Mine is called Clint, and Clint runs the schedule.

### Feeding

Feed it at the same hour every day. A missed gram is nothing; a missed evening is a week
of flat bread.

## The Oven

Steam is the whole trick, and nobody told me.
MD
printf '%s\n' '/.obsidian/' '/.bob/**' '!/.bob/**/' '!/.bob/ref-sources/**/*.json' \
  '!/.bob/ref-sources/**/*.md' '!/.bob/prose-snapshots/**/*.json' \
  '!/.bob/prose-snapshots/**/*.md' >.gitignore
echo '.bob/prose-snapshots/**/original.md -text' >.gitattributes
git init -q --bare "$root/origin.git"
git init -q && git symbolic-ref HEAD refs/heads/master
git config user.name Example && git config user.email example@example.com
git remote add origin "$root/origin.git"
git add . && git commit -qm 'Example vault' && git push -qu origin master

# 1. Number the post's headings, make an album, and bind it.
bob prose format bread_post
bob albums create blog bread_beats -n beat -e 🍞 -s 'Ideas that feed the bread post.' >/dev/null
expect=$(bob albums list -f json | python3 -c 'import json, sys
print(next(a["schema_fingerprint"] for a in json.load(sys.stdin)["albums"] if a["stem"] == "bread_beats"))')
bob albums update bread_beats -i - <<JSON
{"schema_version": 1, "expect": "$expect", "ops": [
  {"op": "field.add", "label": "Claim", "description": "The one thing this beat says."},
  {"op": "field.add", "label": "Section", "kind": "choices", "description": "Where in the post this beat lands.",
   "choices": [
     {"label": "Opening", "description": "Before the first heading."},
     {"label": "The Starter", "description": "Keeping a starter alive."},
     {"label": "Feeding", "parent": "the_starter", "description": "The daily routine."},
     {"label": "The Oven", "description": "Heat and steam."}]},
  {"op": "prose.set", "note": "[[bread_post]]", "sections": {"opening": "preamble"}}
]}
JSON

# 2. Add beats: anchors first, so their folds have a host.
beat() { bob records new beat "$@" >/dev/null; }
beat 'The Doorstop Loaf' -s status=placed -s section=opening -s role=anchor \
  -s claim='Failure is the honest place to start.' -s placement='first line: the loaf that could stop a door'
beat 'A Starter Is a Pet' -s status=to_write -s section=the_starter -s role=anchor \
  -s claim='You feed it, name it, and worry about it on holiday.' -s placement='open on the day it got a name'
beat 'Name It Early' -s status=to_write -s section=the_starter -s role=fold -s host=a_starter_is_a_pet \
  -s claim='A named jar never gets thrown out.' -s placement='one clause on why a named jar survives'
beat 'Clint Runs the Schedule' -s status=to_write -s section=feeding -s role=anchor \
  -s claim='The starter sets your calendar, not you.' -s placement='the jar decides when, not the recipe'
beat 'Same Hour Every Day' -s status=placed -s section=feeding -s role=fold -s host=clint_runs_the_schedule \
  -s claim='Routine beats precision.' -s placement='one sentence: same hour beats same gram'
beat 'Steam Is the Trick' -s status=to_write -s section=the_oven -s role=anchor \
  -s claim='Crust is a steam problem, not a heat problem.' -s placement='the twist nobody mentions until loaf ten'
beat 'The Lid Does It' -s status=to_write -s section=the_oven -s role=fold -s host=steam_is_the_trick \
  -s claim='A lidded pot makes its own steam.' -s placement='two sentences: the cheap fix'
beat 'Bread as a Gift' -s status=seed -s claim='A loaf is a good way to meet a neighbour.'
beat 'Flour Prices' -s status=later -s claim='Good flour costs less than bad coffee.'
beat 'Gluten Chemistry' -s status=cut -s claim='Nobody asked for the diagram.'
bob albums sync >/dev/null
bob prose cues bread_post

# 3. Keep a first version, as text only. Drop -m to print a reading copy too.
bob prose snapshot bread_post -m -l 'first rough draft' -w

cat <<MSG

Practice vault: $BOB_DIR
Point bob at it:  export BOB_DIR=$BOB_DIR BOB_CONFIG_FILE=$BOB_CONFIG_FILE
Delete it with:   rm -rf $root
MSG
