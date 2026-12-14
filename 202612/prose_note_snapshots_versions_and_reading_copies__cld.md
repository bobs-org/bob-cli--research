---
title: "Prose Snapshots — keep the version first, then offer the reading copy"
researcher: cld
date: 2026-12-13
task: "^prose-note-snapshots (bob.md)"
links:
  - "^zettel-albums (bob.md)"
  - "bead:bob-cli-xs"
  - "bead:bob-cli-87"
  - "decisions:reference-sources-are-preserved-write-once"
  - "decisions:prose-notes-are-owned-prose"
  - "decisions:cabinets-absorb-catalogs-at-render-time"
---

# Prose Snapshots — keep the version first, then offer the reading copy

## Bottom line

**Build it, with one change of emphasis.** The task describes snapshots as a side effect
of `bob ref create`. Turn that around:

1. A **snapshot** is the exact Markdown of a prose note, saved once, numbered `v1`, `v2`,
   `v3`, and never changed. Saving one is instant.
2. A **reading copy** is the PDF, reference note and reading task that `bob ref create`
   makes today. It is made *from* a snapshot and carries the same number.

`=` then `s` opens a small card. **Enter** keeps the version and makes a reading copy
(your default). **Shift+Enter** just keeps the version. A Snapshots cabinet lists every
version, newest first, with what changed and how many notes you left on it.

This order is better for three reasons:

- If the PDF step fails, you still have the version.
- "Snapshot without a ref task" needs no special mode, because it is simply step 1.
- `-f reread` isn't needed, because every version has its own name.

The part I would add to your requirements is **"what changed since"**. Your own history
shows why (next section). Without it, the cabinet is a list of dates.

## What your last two days show

You already do this by hand. These are the three readings of `sase_blog_contents`, with
bob's own word counts:

| Version | Saved | Words | Reading copy today | Your notes |
| --- | --- | --- | --- | --- |
| v1 | Dec 12, 08:30 | 1,413 | `sase_blog_contents_261212` | 16 |
| v2 | Dec 13, 08:37 | 1,397 | `sase_blog_contents_261213` | 9 |
| v3 | Dec 13, 14:55 | 1,436 | `sase_blog_contents_261213__v2` | 2 |
| Now | Dec 13, 15:23 | 1,440 | — | — |

Four facts follow from this, and each one shaped the design.

**The draft is converging, and nothing shows you that.** The notes went 16 → 9 → 2. The
live post is exactly four words past v3: "All jokes aside," and "please". Those are the
two notes you left on v3. A card that says `+4 words since v3` tells you that both notes
are in and nothing else moved.

**The reference doesn't keep your text.** It saves the Markdown it printed from, not what
you wrote. A diff of v3 against the note as it stood then shows 175 changed lines.
Punctuation is escaped, wikilinks have become `obsidian://` URLs, and nested lines are
joined. You can't restore or compare from
it. (`-M` keeps the original bytes, but gives up the nicer print.)

**The old versions can still be recovered exactly.** Each reference records the hash of
the note it came from. I matched all three hashes to copies in the vault's git history.
So v1, v2 and v3 can be filled in on day one, with nothing lost.

**The current names will confuse you.** `_261213__v2` means "second reading made on
December 13". It is really the third version of the post. Put a "v3" cabinet row beside a
"(v2)" reference title and you will misread it every time.

## Is this a good idea?

Yes, but mind the size. Here is the case against it.

- **It serves one document right now.** The vault has two prose notes, and one is a
  six-word pointer. The post has a January launch target. This work must never block the
  writing.
- **You already have three kinds of history.** Vault git holds 281 commits that touch the
  post. Obsidian's File Recovery keeps copies every 5 minutes or more for 7 days, on one
  device only ([Obsidian](https://obsidian.md/help/plugins/file-recovery)). References
  keep PDFs.
- **So "never lose text" is not the reason to build it.** Git already does that.

What you don't have is a *chosen* version: one with a number, a reason, and a link to what
you thought when you read it. Other writing tools draw the same line:

- [Figma](https://help.figma.com/hc/en-us/articles/360038006754-View-a-file-s-version-history)
  autosaves every 30 minutes, and lets you save a version with a title and description.
- [Google Docs](https://support.google.com/docs/answer/190843) has named versions, and a
  switch that hides all the others.
- [Scrivener](https://www.well-storied.com/blog/how-to-review-old-drafts-with-scrivener-snapshots)
  calls them snapshots, with titles and a Compare button.

In that picture, git is your autosave and a snapshot is the version you name.

## Changes I'd make to the requirements

| Your requirement | Change | Why |
| --- | --- | --- |
| Snapshot runs `bob ref create` and stores a copy | **Reversed.** Store the copy first, then make the reading copy from those saved bytes. | If the PDF step fails, you keep the version. The PDF and the copy also can't disagree, even if you type while it renders. |
| Use `-f reread` if necessary | **Dropped.** The reading copy is named `sase_blog_contents_v4`. | I dry-ran that name today. It needs no force, even with two readings already made today. |
| Add it to the prose card editor, opened with `=` | **Kept, but that editor doesn't exist yet.** On a Prose Card, `=` only opens the Property Editor on the `title` row. Add a Snapshot action there, on `s`, plus a command and a button on the cabinet. | `s` is free in that editor. A key inside an editor is fast but hidden, so it needs visible doors too. |
| Store copies in "a snapshot directory" | **Made specific:** a hidden, write-once folder under `.bob/`. | Copies in visible folders would not stay unchanged. See "Where versions live". |
| Option to skip the ref task | **Kept,** as a second button on the same card. | No setting to find or remember. |
| Snapshots cabinet | **Kept,** and it also shows word change, reading state and note count. | Dates alone don't help you choose a version. |
| — | **Added: compare.** | Hidden files need a viewer anyway, and the comparison is what you would open it for. |
| — | **Added: an optional name,** such as "after friend review". | It is the one fact bob can't work out. Leaving it blank is fine, and nothing nags. |
| Run in parallel with `bob-cli-x5` | **Wrong ID. It should be `bob-cli-xs`.** | `x5` is a small Bob Refs ⌘P task. `xs` is the Prose Albums epic that came from `^zettel-albums`. |

**Left out on purpose:** a restore command, deleting versions, snapshots of non-prose
notes, automatic snapshots, and agent proofreading (that was the other half of
`^better-prose-notes`). To get an old paragraph back, open the version and copy it.

## The experience

### Taking a snapshot

Press `=` then `s`, run **Snapshot this prose note** from the palette or Command Mode, or
click `＋ Snapshot` on the cabinet. All three open the same card:

```text
┌─ SNAPSHOT ──────────────────────────────────────────────┐
│  Why I built SASE                                   v4  │
│                                                         │
│  1,440 words · +4 since v3                              │
│  Changed   6. What's left for Software Engineers?  +3   │
│            7. Conclusion                           +1   │
│                                                         │
│  Name      after friend review                          │
│            optional                                     │
│                                                         │
│  ┌──────────────────────┐   ┌───────────────────┐       │
│  │ ⏎  Keep + read it    │   │ ⇧⏎  Just keep it  │       │
│  └──────────────────────┘   └───────────────────┘       │
│  PDF and reading task       No PDF, no task             │
│  in sase_blog_v1_draft                                  │
└─────────────────────────────────────────────────────────┘
```

- The card shows the next number, the real change, and where the reading task will go,
  all before you commit.
- The name field has focus, so you can type or press Enter straight away.
- **If nothing changed since v3,** it says `Nothing has changed since v3` and never makes
  an empty v4. If v3 has no reading copy, Enter makes one. Otherwise it offers to open
  the one you have.
- After Enter, a toast says `v4 kept` almost at once. It changes to `v4 ready to read`
  when the PDF lands. A render of this post took 5–7 seconds on athena, before syncing.
- If the PDF fails, the toast says `v4 kept. The reading copy failed`, with the reason and
  a **Try again** button.

**`=` needs one fix first.** When a prose note has no `title:`, `=` jumps straight into a
text field for a new title, so `s` would type the letter "s". The new-prose template has
no `title:`, so every new prose note would hit this. Make `=` open on a short list
instead: Title, Summary, Section numbers, and a Snapshot row. A missing title shows as an
empty row you can fill. The Reference editor already works this way.

On a prose note, the existing **Snapshot note to Highlights** command should open this
same card. Two commands called "snapshot" that do different things would be a trap.

### The cabinet

```text
▾ Snapshots   v3 · 4h ago · +4 words since          ＋ Snapshot    2
  │ Now                                  1,440 words   +4     Compare
  │ v3  Dec 13 14:55                     1,436 words   +39    ✓ 2 notes
  │ v2  Dec 13 08:37                     1,397 words   −16    ✓ 9 notes
  │ v1  Dec 12 08:30                     1,413 words          ✓ 16 notes
```

- **Closed, it still answers the main question:** which version was last, how long ago,
  and how far the draft has moved since.
- A version's name sits after its date when it has one.
- The right-hand chip is the reading copy: `○ to read`, `◐ reading`, `✓ 9 notes`, or a
  quiet `Make reading copy`. Clicking it opens the reference note, where your notes are.
- Clicking anywhere else on a row opens that version.
- The six newest rows show, then `Show 5 older`.
- With no snapshots there is no cabinet. That is the family rule, and `=` `s` still works.
- **Place it above the Prose cabinet.** Cabinets are numbered from the bottom, so nothing
  you already press changes. Outline stays `-1`.

### Opening a version

Versions live in a hidden folder, so Obsidian can't open them as notes. A sheet in the
style of your other cards shows them, read-only:

```text
┌─ v2 · Dec 13 08:37 · read-only ─────────  ‹ v1   v3 ›  ─┐
│   [ Changes since ]   Changes in v2    Full text        │
│                                                         │
│   6. What's left for Software Engineers?     +54 −18    │
│     … I'm still proud to call myself a …                │
│     ⋯ 3 paragraphs unchanged                            │
│                                                         │
│   [ ] step   c view   o reading copy   y copy   esc     │
└─────────────────────────────────────────────────────────┘
```

- **Changes since** compares the version with the live note. It is the default, because
  the usual question is "what have I done since I read this?"
- **Changes in** compares it with the version before it.
- **Full text** renders the old version in your reading font, with working links. Select
  anything and copy it.
- Mark changes with colour *and* with underline or strikethrough, so colour is never the
  only signal.

Two details decide whether the comparison is useful:

1. **Compare whole documents, then label each change with its section.** Between v1 and
   v2 you split the Conclusion and moved most of it into a new section 6. Comparing
   section by section reports that as `−624` and `+585`. Comparing the whole document
   gives about 300 words each way.
2. **Ignore bob's own section numbers.** Adding one section renumbers every later
   heading, and those aren't your edits.

## Where versions live

```text
.bob/prose-snapshots/sase_blog_contents/
  v3--70a1e6a109f1/
    source.md       exact bytes, written once
    snapshot.json   number, name, time, host, hash, word count, reading copy
```

This copies the store your references already use
(`decisions:reference-sources-are-preserved-write-once`). I compared four places:

| Option | Verdict |
| --- | --- |
| **Visible copies,** `sase_blog_contents/v3.md` | No. They wouldn't stay unchanged: `bob prose format` and `bob ref rename` both rewrite links across vault notes, and Obsidian can do the same on a rename. Each copy would also repeat every link in the post as a new backlink (80 links today) and show up twice in search. |
| **Git bookmarks** (just remember a commit) | No. It saves 12 KB, but Obsidian and the plugins can't read it, and it breaks if vault history is ever rewritten. The vault's `.git` is already 2.6 GB, so a cleanup is likely some day. |
| **Derive it from references** | No. The saved text isn't yours, and there is no "just keep it". |
| **Hidden write-once store** | **Yes.** It stays unchanged, syncs through git, adds no clutter, and agents can read it from disk. |

The cost is small: about 12 KB per version, against about 100 KB for each PDF.

Things to know about it:

- **The note itself is never touched.** There is no new frontmatter key, so
  `decisions:prose-notes-are-owned-prose` holds.
- **Only the note's own text is frozen.** Images, embeds and extracted child notes are
  not. The post has no embeds today. If a note does, the card should say
  `2 embeds aren't frozen`.
- **Old links can go dead** when a record is renamed later. That is honest history.
- **Sync needs one new line in the vault's `.gitignore`,** for `snapshot.json`. The `.md`
  files already sync.
- **Renaming a prose note** must carry its versions along. Plugin and bob renames move the
  folder. If a rename slips past both, bob re-joins them by matching the note's `created`
  stamp. It does that only when the old path is gone and exactly one note matches.

## How it works underneath

**Commands.** Four flat verbs, following the CLI rules:

| Command | Does |
| --- | --- |
| `bob prose snapshot NOTE` | Keep a version and make its reading copy. `-k` just keeps it, `-n` names it, `-a 2` makes the reading copy for an older version, `-d` previews. |
| `bob prose history NOTE` | List versions with their reading state. |
| `bob prose diff NOTE [FROM] [TO]` | Compare. With no versions, the latest against the live note. |
| `bob prose import-readings NOTE` | One-time fill-in from past references. Previews unless `-w`. |

**Order of work for a snapshot:**

1. Obsidian formats and saves the note. If either fails, stop and say so.
2. bob takes the vault lock and reads the note **once**.
3. It picks the next number and writes the folder in one atomic step. The version is now
   safe, and bob reports it.
4. It releases the lock and renders the PDF from those saved bytes.
5. It files the reference through the existing path
   (`decisions:references-are-ingested-at-birth`).

Step 4 never reopens the note. Today `bob ref create` reads it itself, so it needs a way
to accept saved bytes plus the note's identity.

**Reading copy details.** My dry run with a plain `-N sase_blog_contents_v4` showed three
things the snapshot command must supply:

- **Parent.** The task would go to `sase_blog`, not `sase_blog_v1_draft`. Use the parent
  of the newest reading copy.
- **ID.** None is written unless asked for. `decisions:reference-ids-follow-file-stems`
  wants it to match the filename.
- **Title.** Use `Why I built SASE · v4`. Without help it gets only the date.

The reference should also list all earlier reading copies. Today that list only covers
the same day, so December 13's second reading doesn't know about December 12's.

**Feeding the cabinet.** Cards must never start bob just to paint. Bob Prose already calls
`bob prose outline` when you open or save a prose note, and that call takes 8 ms. Add a
`snapshots` section to its answer. Don't scan references to find reading copies: that
report takes about 680 ms. Store the reading copy's name in `snapshot.json`, and check it
against the reference's recorded hash.

**Two hosts at once.** The lock and the pre-sync make a clash unlikely. If both somehow
make a v4, the hash in the folder name keeps both. Show both rows with their host names,
and have `bob ref doctor` report it.

## Working alongside Prose Albums (`bob-cli-xs`)

| Piece | Overlap | Plan |
| --- | --- | --- |
| Store, history, compare | None | Start any time. |
| Reading copy from saved bytes | Light. `xs.5` changes album PDFs in the same module. | Start any time, and rebase often. |
| Snapshot card and `=` `s` | Small | Start any time. |
| Cabinet | **Real.** `xs.7` adds the Beats cabinet to the same files. | Wait for `xs.7`. |
| Live acceptance | `xs.13` deletes 71 arrow lines from the post. | **Take v4 just before it, with "Just keep it".** |

That last row is the ideal first use: a large automated edit to your post, a version worth
keeping, and nothing new to read.

## Build order

1. **Versions** (bob-cli). Store, `snapshot -k`, `history`, the sync rule, a doctor check.
2. **Reading copies** (bob-cli). Render from saved bytes, `_vN` names, parent, ID, title,
   and the one-time import.
3. **Compare** (bob-cli). Whole-document word diff, labelled by section. The `similar`
   library is already a dependency.
4. **Card** (bob-plugins). The `=` list, `s`, the command, the toasts.
5. **Cabinet** (bob-plugins, after `xs.7`).
6. **Version sheet** (bob-plugins).
7. **Live acceptance** on the real post.

If you want less, ship 1, 2, 4 and 5 plus a sheet with **Full text** only. That meets your
stated requirements. I would still build Compare, because it is the piece you would use
daily while revising.

**It is done when, on the real post:**

- Import gives v1, v2 and v3, and each saved file's hash matches its reference's record.
- Before any new edit, the cabinet reads `+4 words since v3`, and Compare shows exactly
  "All jokes aside," and "please".
- A forced PDF failure still leaves v4 in the cabinet, with a working **Try again**.
- Typing during the render changes neither the version nor the PDF.
- Snapshotting twice without an edit makes no second version.
- `=` then `s` opens the card on a prose note with no `title:`.
- `-1` still opens Outline.
- It works from Obsidian on the Mac. Of the 16 note PDFs in the store, 15 were made on
  athena and only one on the Mac, so that path is barely tested.

## Questions for you

1. **Should `bob ref create` on a prose note also keep a version?** I recommend yes, for
   whole-note runs. Otherwise a reading copy made from the terminal is missing from the
   cabinet. It would then use the `_v4` name too.
2. **When you snapshot over a version you never read, should the card offer to cancel the
   old reading task?** You did this by hand on December 13 for the "not ready" section,
   marking the old one superseded. I recommend offering it, off by default, after the
   first version ships.
3. **Is a sheet enough, or do you want old versions beside the draft in a split?** I
   recommend starting with the sheet. No Bob plugin has a custom pane yet.

## Something you can do today

You don't need to wait for any of this to get clean names:

```bash
bob ref create sase_blog_contents -N sase_blog_contents_v4 -i \
  -T "Why I built SASE · v4" -P sase_blog_v1_draft
```

## Found along the way

**Footnotes don't print in note PDFs.** Page 1 of your reading copy shows the post's four
footnotes as one run-on paragraph, `[1]: TODO … [2]: TODO …`. The `-M` mode prints them
correctly. I reproduced it with a two-line note and recorded it on `bob-cli-87`, the
in-progress epic that owns that print style. Fix it before your final proofread.

## Evidence and limits

**Checked directly on 2026-12-13:**

- The hash of each of the three references against vault git commits `cbbbee6f0`,
  `b755e3169` and `8ae2aebb9`.
- The live difference from v3, and bob's word counts for all four texts.
- Dry runs of `bob ref create`, and two real renders into a scratch copy of the vault.
- Timings on athena, with `bob` 0.8.0.
- The Prose Card's `=` handler, its missing-title path, and the cabinet numbering code in
  bob-plugins.

**Not checked:**

- Nothing was built, and I did not open Obsidian. The card, cabinet and sheet are drawings.
- Render time on the Mac is unknown.
- The effort behind each build step is a judgement, not an estimate.

**Decisions this follows:** `prose-notes-are-owned-prose`,
`reference-sources-are-preserved-write-once`, `references-are-ingested-at-birth`,
`reference-ids-follow-file-stems`, `cabinets-absorb-catalogs-at-render-time`,
`card-editors-cover-authored-type-fields` (no new authored key, so no new editor row) and
`q-and-ctrl-bracket-mirror-esc`.

**If you approve it,** the plan should ask permission for one new decision record (prose
snapshots are exact, hidden and write-once), one glossary entry (Prose Snapshot), and
updates to the Prose Card and Cabinet entries.
