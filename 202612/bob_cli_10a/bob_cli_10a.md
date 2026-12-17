# Where Bob’s PDF links go

In Highlights, clicking **cropped screenshot** once produced macOS error −50.
The PDF contained a relative filename. After the report moved into the
library, Highlights couldn’t find the image.

With [bob-cli-10a](https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-10a/README.md),
Bob resolves links before the files move. **If Bob can’t resolve a
local link, it prints the label as text and warns you.**

![How Bob chooses a destination for each local file link.](routes.png)

**Click and Copy now agree.** The old renderer put `routes.png` in this PDF
and left it out of Bob’s Copy list. Now Bob saves the image under
`_generated/ref-files/` in the vault. The PDF and Copy list both use the same
Obsidian link, which still works after the source folder disappears.

Bob checks the finished PDF and removes broken clicks from both the PDF
and `bob ref links`. This check skips imported PDFs. Jump to the
[library audit](#library-audit) and use the return arrow to come back.

## Try these links in Highlights

On the Mac, compare the first two links. Bob recognizes the earlier report
by matching its saved source. If the reference has no PDF, the plugin opens
its note.

| Try | What should happen |
| --- | --- |
| [Original investigation](../ref_pdf_local_links/ref_pdf_local_links.md) | Highlights opens the earlier PDF through `bob-ref`. |
| [Its reference note](obsidian://open?vault=bob&file=ref%2Fchat%2Fref_pdf_local_links.md) | Obsidian opens the note for that PDF. |
| [Full-size diagram](routes.png) | Obsidian opens a saved PNG in the vault. |
| [Audit worksheet][sheet] | Obsidian opens the Counts section with its chart. |
| [Rendering rules](https://github.com/bobs-org/bob-cli/blob/80b66db86477d5be4d04a1269ef76f6054882052/docs/highlights-create.md#local-file-links) | The browser opens the rules on GitHub. |

**Two intentional warnings.** [Report folder](./) and
[absent note](obsidian://open?vault=bob&file=missing-bob-cli-10a-control.md)
should both lose their clicks. Bob rejects the folder before printing.
Its final check removes the missing note’s click even if the text stays blue.

## Library audit

The [December 17, 2026 audit](https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-10a/bob-cli-10a.7.4.md)
found **890 dead links in 167 of 704 Bob-rendered PDFs**. Each square
represents one PDF. Relative paths accounted for 878 of the 890 failures.

![The same PDF can contain several dead links.](link-audit.png)

`bob ref doctor` now checks PDF links and verifies saved copies by checksum.
It rechecks Obsidian destinations even when a PDF hasn’t changed.
[Repairing older PDFs](https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-10j/README.md)
still needs separate approval.

**Test result.** In a test vault, `bob ref create -d` predicted one reference,
three copies and one rejected folder. The render matched that preview.
All eight URLs matched the catalog, and all three copies matched byte for
byte. I tested the PDF code from `80b66db8` on Linux. Mac clicks remain untested.

[sheet]: audit.md#Counts
