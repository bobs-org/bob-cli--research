# Use `##` to launch an agent from a Google Keep note

Research for bead `bob-cli-15x` (`sase_bob.md#^use-hash-hash-for-gkeep`). This report recommends building the change, with four adjustments called out below. The work is a parser and docs change in bob-cli. The sase and sase-bob repositories stay consumers of the same fence.

## Recommendation

Keep the pipeline that already files one task and starts one agent. Change only what counts as the agent trigger, and where the task ends and the recipe begins.

On the phone, the note looks like this:

```text
Rotate the relay key
Last done in June.

#+tailnet #plan Check the runbook first.
```

The agent bit is the Keep label created by typing `##` (the chip's name is `#`), or the whole word `##` on that same last line. Text before `#+tailnet` is the task. Text after it is the SASE block, copied exactly, so `#plan` and any `#name(args)` expand as they do in any other block. `#@apollo` is still lifted out of that text into the fence's `sase @apollo` info string.

`#sase` keeps today's meaning, today's adjacency rule, and today's split. It is not deleted. The phone guide stops teaching it.

## What Bryan showed

Both screenshots are one Keep note, title `Title`, body:

```text
foobar
- Some note..
```

and a row of blue hashtag links, with chips under the note. Edited times in the screenshots are 12:14 and 12:13; the task lists both at 12:15.

| Shot | Hashtag row in the body | Chips |
| --- | --- | --- |
| `image-1.png` | `#+sase #grill #plan ##` | `#`, `+sase`, `grill`, `plan` |
| `image-2.png` | `#+sase #grill #plan` | `#`, `+sase`, `grill`, `plan` |

Keep's hashtag gesture is `#` plus the label name. The chip shows the name, and the `#` stays in the body as a link when the user typed it there.

- `#+sase` is one link and one chip named `+sase`. A `+` is legal in a label name. bob already accepts a label `+bob`.
- `#grill` and `#plan` are chips `grill` and `plan`.
- `##` is a chip named `#`. `image-2.png` has that chip and does not have `##` in the body. That is the task's definition of "anywhere": the note is labeled with the trigger, and the characters `##` need not appear in the text.

This was not checked against a live Keep account. The adapter copies `label.name` through unchanged (`scripts/gkeep_adapter.py`, `serialize_note`). The implementation should accept label names `#` and `##`, and lock whichever one the adapter returns with a fixture. Accepting both is cheap and survives a wrong guess about the stored name.

## What the code does today

`src/native/gkeep/tags.rs` is the only reader of these tags. `docs/gkeep.md` ("Tags") and `docs/guides/launch-an-agent-from-your-phone.md` describe the same rules. They match `decisions:keep-notes-launch-one-agent`.

A tag is a whole word: `#sase` (any case), `#+name`, or `#@machine`. Names are letters, digits, `_`, and `-` (`is_route_token`). A Keep label counts as the same tag with or without a leading `#`, and a label belongs to the whole note, so it does not have to sit beside a typed tag.

The title, the body, and the checklist items are one text. A run of those tags with only whitespace between them is a group. Text before the group is the task. Text after the group is the recipe, copied exactly. Checklist items after the group become `- [ ]` / `- [x]` lines. With labels only, there is no group, and the whole text is the task. The recipe is empty. The test `labels_are_tags_for_the_whole_note` states that on purpose: a note labeled `sase` and `+bob` whose body is `#plan Soon.` files `#plan Soon.` as the task and sends no recipe.

Without `#sase`, nothing is a recipe. `#+name` only chooses the project note. A `#@machine` stays ordinary text.

Tags that are not labels and do not sit in one group are `apart` ("Put `#sase` and `#+bob` together"). The decision rejected "launch when both tags are anywhere" because a note that merely discusses the tags would launch. It also rejected "take the text right after `#+name` as the recipe" because, with another order, `#sase` would land in the recipe.

`route.rs` turns an agent recipe into one Zone 4 fence via `render_sase_fence_lines`. The machine is the info string (`sase` or `sase @apollo`), not a word inside the payload. An alias such as `tailnet` is written once at the front of the payload as `+tailnet`, unless the payload already starts with `+` or the note's `sase_project:` is already that name. An empty payload and no machine omit the fence. bob does not expand macros. The payload is opaque UTF-8. `decisions:task-owned-sase-blocks` is why: one direct `sase` fence, carried byte for byte, and a signed agent cannot edit it.

Neither token in the screenshots is a tag today:

- Body word `##`: `Tag::parse` strips one `#` and looks for `sase`. The rest is `#`, which is not a name. The word stays in the text.
- Label `#`: `Tag::from_label` does not map `#` or `##` to the agent bit. The chip is an ordinary label and is rendered on the `🏷` line.

So `#+sase #grill #plan ##`, with or without the `#` chip, is a project filing with no agent and no recipe. `#grill` and `#plan` stay in the task body. That is the bug the screenshots are pointing at.

There is a second footgun once macros sit between routing tags. `#plan` is not a tag, so it breaks the group. `#sase #plan #+bob Go` is `apart` and does not launch. The phone order in the screenshots, `#+project`, then macros, then `##`, would be `apart` as soon as `##` was recognized as a tag that had to touch `#+project`.

## How a recipe becomes a launch

sase-bob does not read Keep. It analyzes the fence bob already wrote (`src/bob_sase/sase_block.py` over sase's `analyze_sase_block`). sase's macro lexer only treats `#` plus a name that starts with a letter or `_` as a macro (`MACRO_PATTERN` in `src/sase/macro/_processor_lexical.py`). Consequences for this design:

- `#plan` and `#grill(lead_model=@xxlarge)` are macros. Arguments, colon forms, and line forms have to be in the fence text. A label name cannot hold them.
- `##` is not a macro. Left in the payload it is literal text, and at the start of a line it looks like a Markdown heading. Strip it before the fence.
- `#sase` left in the payload is an unknown macro. The analyzer warns and does not error (`test_unknown_macro_is_warning`). The word is then passed to the agent. Strip it too when it falls inside the new recipe span.
- `#@apollo` is not a macro either. The machine moves only if bob lifts it into the info string. Leaving it in the payload drops the machine.
- An unknown `#name` is a warning, not `sase_block_unresolved_controls`. `has_unresolved_controls` means a plan or linker flag could not be resolved, not "this macro does not exist." Injecting every leftover label as `#name` would not refuse the launch. It would put `#errands` in the prompt.
- The `🏷` line runs through `escape_request_tags`, which writes `\#` in front of request tags. A macro that exists only on that line will not expand. Expansion happens only for tokens inside the fence.

sase's own decisions do not govern Keep tags. The bob-cli decisions that do are `decisions:keep-notes-launch-one-agent`, `decisions:task-owned-sase-blocks`, and `decisions:machine-owns-agent-request` (only the writer host hands a note over). None of those asks for a new command, a new fence shape, or a sase-core lexer change.

## Is this a good idea?

Yes. The shipped grammar assumes a text note: type `#sase #+project` as adjacent words, and put the recipe after that group. Keep's hashtag UI no longer works that way. Each `#word` becomes a label chip, the chip can be applied from the picker with no characters in the body, and a macro between `#sase` and `#+project` is already a hard error. `##` is a short, reusable chip that means "an agent does this" without spending a label on the word `sase` and without sitting in a specific place in the sentence.

I would not build a second pipeline. I would not teach sase-bob to parse Keep, and I would not make the whole note body the recipe. The screenshots want `foobar` and `- Some note..` to stay the task. The fence bob already writes is the right handoff. The trigger and the split are what is wrong.

The request as written is a little too wide, and it reverses two clauses of a decision that was accepted for a reason. The adjustments below keep the launch-safety properties and still match both screenshots.

## Adjustments

These are narrower or wider than the bead text on purpose.

1. **Keep `#sase` working.** The bead says "instead of `#sase`." A hard cut stops notes already tagged the old way, and it makes the published phone guide lie until the next release train (`decisions:bob-cli-releases-ride-a-daily-train`; do not edit `Cargo.toml` or `CHANGELOG.md`). `#sase` stays a trigger under the current group, split, and `apart` rules. Docs and the happy path show `##` only. Removing `#sase` can be a later decision once no waiting note still uses it.

2. **"Anywhere" means the label, not any `##` in prose.** The bead defines the word: the note might be labeled with `##` and not contain `##` in its text. It does not say that a sentence which mentions `##` launches. The decision rejected "both tags anywhere" for that reason (`Explain #sase` / `to people using #+bob` is `apart` today and must stay `apart`). A body `##` counts only when it shares a line with `#+project`, or sits on a line that is only tags, macros, and directives. A label named `#` or `##` counts with no position. Mid-sentence `##` stays prose and does not arm.

3. **"All text after `#+project`" means all non-routing text after it.** Routing words are still removed and interpreted, wherever they sit: the trigger, the chosen `#+project`, and `#@machine`. Otherwise `#@apollo` after the project becomes recipe prose, the fence loses its machine, and `#sase` or `##` is handed to the agent. This is the rejected alternative in the decision, recovered safely because those words are stripped before the payload is stored. Two different `#+` names are still `two_projects`. Two different `#@` names on an agent note are still `two_machines`.

4. **Do not invent macros from labels.** "Macros expand properly, which may or may not be Google Keep labels" is satisfied by copying the post-project text unchanged, so `#grill` expands whether or not a chip named `grill` also exists, and a chip never deletes or duplicates that token. Labels cannot carry `#name(args)`, `#name: arg`, or `#name:: text`. Appending every leftover label as `#name` would also append organizational labels (`home`, `errands`) as unknown macros in the prompt. A label-only `grill`, with no `#grill` in the text, does not expand. That case is not what the screenshots show. Revisit it only if Keep starts deleting the hashtag from the body.

`#+project` itself may still be a label with nothing in the text, as today. Then there is no split point: the whole note is the task, and the recipe is empty (plus the alias prefix when the route needs one). The phone guide should say to type `#+project` in the body. Both screenshots already do.

## Rules that do not change

Cite these in the plan. Do not reopen them.

- One note starts one agent, ever. An edit after the handoff is a `· revised` task without `#agent`. Redo is in Obsidian. (`decisions:keep-notes-launch-one-agent`)
- Only the `agents.writer` host hands a note over, after two quiet minutes. Pinned, shared, archived, and already imported notes do not launch. (`decisions:machine-owns-agent-request`)
- The receipt is written before the task. Marks on the title only display. A pull archives a handed-over note and does not import it again.
- The task owns one `sase` fence in Zone 4. bob stores the payload byte for byte and does not learn SASE grammar. (`decisions:task-owned-sase-blocks`)
- A pull with `gkeep.sync: off`, or `pull -i`, still files the note as an ordinary task. Sync stays opt-in.
- No new CLI flag, no new JSON field. `problem.kind` strings stay. Hint sentences may change (`## needs #+project`). That is copy, not a schema break, so it does not need a `!` commit mark. Tests in `tests/gkeep_list.rs` assert the old `#sase needs #+project` sentence and have to move with the copy.

The new behavior needs a new decision record, not an edit to the claim in `decisions:keep-notes-launch-one-agent`. Mark that record partly superseded (status and `superseded_by` only). The new record should say: the agent bit is `##` (label `#` or `##`, or a tag-line token) or legacy `#sase`; for a `##` note the recipe is the non-routing text after `#+project`; legacy `#sase` keeps the group. Workers write it through the memory-write skill.

## What each repo does

| Repo | Change |
| --- | --- |
| bob-cli | `src/native/gkeep/tags.rs` and its tests. Hint copy in list/sync if it still says `#sase`. `docs/gkeep.md` and `docs/guides/launch-an-agent-from-your-phone.md`. A new decision strand. |
| sase | None. The fence payload is ordinary macro text after bob strips `##`. No lexer change, no sase-core pin move. |
| sase-bob | None. It already analyzes the fence and refuses a bad block. `#grill` and `#plan` are not a new composition. |

`route.rs` can stay as it is if `NoteTags.recipe` and `NoteTags.machine` already mean the right strings. The alias prefix in `recipe()` stays.

## Resulting read of the screenshots

Labels `["#", "+sase", "grill", "plan"]`.

| Body row | Agent | Task | Recipe |
| --- | --- | --- | --- |
| `#+sase #grill #plan ##` | yes, body token and label | title `Title`; notes `foobar` and `- Some note..` | `#grill #plan` |
| `#+sase #grill #plan` | yes, label `#` only | same | `#grill #plan` |

`##` is not in the fence. `grill` and `plan` are not appended again from the chips. If `sase` is an alias whose note does not already declare that `sase_project`, the payload is `+sase #grill #plan`, which is today's alias rule.

Legacy, unchanged:

```text
#sase #+tailnet #@apollo #plan Check the runbook first.
```

still yields machine `apollo` and payload `+tailnet #plan Check the runbook first.` when `tailnet` is an alias.

Newly accepted, because `##` does not use `apart`:

```text
#+bob #plan #grill Go ##
```

payload `#plan #grill Go`. Today this cannot launch even after recognizing `##`, because `#plan` breaks the group.

Still refused:

```text
Explain #sase
to people using #+bob
```

`apart`, no agent. And a prose `##` in a sentence, with `#+bob` on another line and no `#` label, does not arm.

## Tests the workers should add

In `tags.rs`, next to `labels_are_tags_for_the_whole_note` and `agent_notes_split_into_a_task_and_a_recipe`:

- Both screenshot rows above, including the blank line and the `- Some note..` line, so the task notes are not swallowed into the recipe.
- `##` on the project line with no label, macros between `#+project` and `##`: not `apart`, recipe is the macros.
- Label `#` only, `#+project` only in the text: agent, recipe is the trailing text.
- Label `##` as well as `#`, in case the stored name is the typed token.
- `#grill` in the recipe and a chip `grill`: recipe contains `#grill` once.
- Chip `grill` and no `#grill` in the text: recipe does not gain `#grill`.
- `#@apollo` after `#+project` on a `##` note: machine is set, payload does not contain `#@apollo`.
- Mid-sentence `##` with `#+project` elsewhere and no trigger label: not an agent, `##` remains in the text.
- The existing `#sase` table, including the multi-line group and the `apart` prose case, stays green.
- A route-level assertion that the fence info string and payload match the recipe, not only the tag struct.

## What the planner should tell workers

- Read `decisions:keep-notes-launch-one-agent`, `decisions:task-owned-sase-blocks`, and `decisions:machine-owns-agent-request` before editing. The new decision is part of the change, written through the memory skill. Do not rewrite the old claim in place.
- Read the docs memory before editing `docs/gkeep.md`, the phone guide, or any help text those pages quote.
- Do not edit the vault. Do not bump the version or the changelog.
- The bead stays with the planner. This report does not close it.

Bryan can check the result by filing the two screenshot notes (one with `##` typed, one with only the `#` chip), waiting out the quiet period on the writer host, and confirming each task's fence payload is `#grill #plan` with no `##`, that `foobar` is a note under the task rather than inside the fence, and that an old `#sase #+project` note still launches as the phone guide used to describe.
