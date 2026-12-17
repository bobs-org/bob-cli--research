# Where Bob’s PDF links go after the update

**Try “Original investigation” on page 2.** In the first PDF, that link
sent Highlights to a relative Markdown path. The file wasn’t there, and
macOS returned error −50. The new PDF points to the investigation’s
library entry, so Highlights can open the earlier PDF.

With [bob-cli-10a](https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-10a/README.md),
Bob resolves local links while it still has the source folder.

![How Bob chooses a destination for each local file link.](routes.png)

**What changed on Apollo?** The filed report’s Copy list had six links.
It missed the investigation, diagram and worksheet, and included a
nonexistent note. Rendering the same Markdown with the updated Bob
added the three working destinations and dropped the bad one. **All eight
remaining URLs matched the PDF.**

Bob checks the finished PDF before filing it. Imported PDFs skip this
check. Jump to the [library audit](#library-audit) and use the return
arrow to come back.

## Try these links in Highlights

The first two links lead to the same work. The first should open the PDF.
The second should open your notes. If a reference has no PDF, Bob opens
its note instead.

| Try | What should happen |
| --- | --- |
| [Original investigation](../ref_pdf_local_links/ref_pdf_local_links.md) | Highlights opens the earlier PDF via `bob-ref`. |
| [Its reference note](obsidian://open?vault=bob&file=ref%2Fchat%2Fref_pdf_local_links.md) | Obsidian opens the note for that PDF. |
| [Full-size diagram](routes.png) | Obsidian opens the saved PNG. |
| [Audit worksheet][sheet] | Obsidian opens the Counts section with its chart. |
| [Rendering rules](https://github.com/bobs-org/bob-cli/blob/80b66db86477d5be4d04a1269ef76f6054882052/docs/highlights-create.md#local-file-links) | The browser opens the rules on GitHub. |

**Two labels should do nothing.** Bob rejects [Report folder](./) before
rendering. The finished PDF check removes the click from
[absent note](obsidian://open?vault=bob&file=missing-bob-cli-10a-control.md)
even if its text stays blue. Both produce warnings.

## Library audit

The [December 17, 2026 audit](https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-10a/bob-cli-10a.7.4.md)
found **890 dead links in 167 of 704 Bob-rendered PDFs**. Each square is
one PDF. Relative paths caused 878 of the 890 failures.

![A single PDF can contain several dead links.](link-audit.png)

`bob ref doctor` checks links and verifies saved copies by checksum.
Updating Bob leaves old PDFs unchanged. [Repairing them](https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-10j/README.md)
requires separate approval.

**Verified on Apollo.** Installed Bob `0.10.0+38.g8fa4f09` filed the
report in a test vault. The PDF, catalog and three byte-identical copies
arrived together. I checked the link targets and return arrow on Linux.
The Mac clicks remain untested.

[sheet]: audit.md#Counts
