# Do I have to type the section headings in a prose album's note?

> **Request:** Do I need to manually type out the section heading for every section in a prose
> album's target prose note? Or are they auto-generated?

**Yes, you type them.** Bob never adds a heading to your post. It numbers the ones you type and
checks that their words match the album's sections.

![The heading "## 2. Shaping" split into three parts. You type the hash marks and the word Shaping. Bob adds the number 2 on save.](who_writes_a_heading.png)

*Figure 1. You write the heading. Bob writes the number.*

## What happens when you add a section

![Three steps. One: after Shaping is added to the album, the post is unchanged and Bob's plan says no heading yet. Two: you type the Shaping heading and the plan finds it. Three: on save, Shaping becomes section 2 and The Oven becomes section 3.](adding_a_section.png)

*Figure 2. Adding a section to the album doesn't touch the post. Typing the heading connects the two.*

You can type headings as you reach them. A missing one shows up as a note in
`bob albums check`, not a warning or an error, and nothing is blocked.

## Does every section need its own heading?

Almost. There are two exceptions, both set with `b` in the album editor:

| The section is… | What to do |
| --- | --- |
| An ordinary section | Type a heading with the same words. Case, punctuation, emoji, and numbers don't matter. |
| The opening, before any heading | Match it to the opening. No heading needed. |
| Worded differently in the post | Match it to that heading by hand. |

## Three things to watch for

- **Renaming doesn't carry over.** If you rename a section in the album, the post keeps its old
  heading, and the section shows "no heading yet" until you change one to match.
- **Capture won't create the heading.** `@bread_post#Cooling some text` with no Cooling heading
  puts the bullet at the very top of the post, with no warning. Type the heading first.
- **Track pages aren't your post.** Bob does generate a page for each album section, under
  `tracks/section/`. Those list your beats and are read-only.

## Why it works this way

It was a deliberate choice. Generating headings from the album was considered and rejected,
because the real post's headings had already outgrown the album's labels. So Bob reports a
mismatch and leaves the fix to you.

---

**How this was checked (2026-12-14).** I ran the steps in Figure 2 with `bob` `2f5437d2` in a
throwaway copy of the [guide's bread example](../prose_albums_snapshots_guide/prose_albums_snapshots_guide.md).
The post was byte-for-byte the same after the album change and sync. The rename, the by-hand
match, and the capture result were run there too. I used the command line, so numbering came from
`bob prose format`. In Obsidian on a desktop, Bob Prose runs the same command on save by default;
that part is from its docs (bob-plugins `22e43ec8`), not tested here.

Sources: bob-cli `docs/records.md` ("Prose albums", "Heading alignment"), `docs/prose.md`
("Section numbering"), and `docs/capture.md` ("Section bullets"); bob-plugins `docs/albums.md`
("Prose binding") and `docs/bob-articles.md` ("Formatting prose notes"); decision record
`decisions:prose-albums-bind-one-authored-note`.
