# PDF link audit worksheet

## Counts

The [audit log](https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-10a/bob-cli-10a.7.4.md)
records the December 17, 2026 scan of references with saved Markdown.

![Each square is a PDF. Orange squares mark PDFs with at least one dead link.](link-audit.png)

| Measure | Calculation | Result |
| --- | --- | --- |
| PDFs with a dead link | 167 ÷ 704 | 23.7% |
| PDFs with none flagged | 704 − 167 | 537 |
| Dead links | 878 relative + 7 unknown schemes + 5 remote jumps | 890 |
| Share caused by relative paths | 878 ÷ 890 | 98.7% |

A single PDF can contain many dead links. The two percentages count different things.
