# Why `just install` got so slow on the Mac

> **Question:** What made `just install` compile times jump in the last day or so, and
> what should we do about it? Measured on 2026-12-21 at commit `3f8c0935`.

## Bottom line

**The compiler now needs more memory than the MacBook has.** Compiling `bob_cli` peaks at
about 8.7 GB, and the Mac has 8 GB. When memory runs out, macOS swaps to disk, and an
8-minute build becomes a 43-minute one. No single commit caused this: the crate has nearly
doubled in size since November 7.

**Recommended fix:** stop compiling on the Mac. Build the Mac binary in CI and have
`just install` download it. Until that exists, use this on the Mac:

```bash
CARGO_PROFILE_LOCAL_INSTALL_LTO=off just install
```

For a one-commit change it cuts compiler CPU work by about 70%. It also makes `bob` 10–17%
slower and does not lower peak memory, so treat it as a stopgap.

## What happened

![Dot chart of compile minutes per install from December 12 to 21. The Linux server stays between 2 and 4 minutes. The MacBook ranges from 1 to 18 minutes, then its last three installs take 21, 38 and 43 minutes.](install_minutes.svg)

- **Only the Mac jumped.** Its median compile went from 7.3 minutes (Dec 12–18) to 13.1
  (Dec 19–20). The last three installs today took 21, 38 and 43 minutes. The Linux server
  stayed under 5.
- **It adds up.** The Mac recompiled `bob_cli` eight times today, for 160 minutes in total.

## Why

![Line chart of peak compiler memory against crate size: 4.7 GB on November 7, 7.4 GB on December 5 and 8.7 GB on December 21, crossing the Mac's 8 GB line at about 1.2 million lines.](memory_vs_size.svg)

Nearly all of the code is in one crate, so one compiler process must hold all of it. The
crate grew from 0.67 to 1.30 million lines in six weeks, and memory grew with it.

I caught the 43-minute build while it was running:

| Mac during the build | Value |
| --- | --- |
| Memory the compiler was using | 8.9 GB |
| Part of that actually in RAM | 0.09 GB |
| Swap in use, all programs | 10.2 GB |
| CPU the compiler was getting | 12% of one core |

Two Swift release builds and Obsidian were competing for the same memory. That probably
explains why this evening was so much worse: three installs earlier today, on nearly the
same code, took about 8 minutes each. I did not see what was running during the 21- and
38-minute builds.

## Why a compiler flag is not enough

![Line chart of compiler memory over one build. It climbs to 6.5 GB while reading and checking the code, before optimization starts, then peaks at 8.7 GB.](memory_timeline.svg)

The compiler reaches 6.5 GB before optimization settings have any effect. Every setting I
tried still peaked near or above 8 GB:

| Setting | Build | Compiler CPU | Peak memory |
| --- | --- | ---: | ---: |
| Today's profile | full | 1,491–1,517 s | 8.7 GB |
| LTO off | full | 828–915 s | 8.2 GB |
| LTO off, `opt-level=1` | full | 779 s | 8.9 GB |
| LTO off, incremental off, 16 codegen units | full | 793 s | 10.6 GB |
| Today's profile | one-commit change | 1,025 s | 7.7 GB |
| **LTO off** | one-commit change | **293 s** | 7.9 GB |

LTO is link-time optimization, a final pass that optimizes across the whole crate.

## What to do

```mermaid
---
title: "How should the Mac get a new bob?"
accTitle: "Mac install today versus proposed"
accDescr: "Today the Mac compiles every commit itself. Proposed: another machine builds it and the Mac downloads the result."
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 24
    wrappingWidth: 220
---
flowchart LR
  subgraph TODAY["Today"]
    direction TB
    C1["`**New commit**`"] -->|"just install"| M1["`**Mac compiles it**<br/>needs 8.7 GB, has 8`"]
    M1 -->|"8 to 43 min"| B1["`**New bob on Mac**`"]
  end
  subgraph NEXT["Proposed"]
    direction TB
    C2["`**New commit**`"] -.->|"push"| R2["`**CI Mac compiles it**<br/>about 23 min, off your Mac`"]
    R2 -.->|"just install<br/>downloads it"| B2["`**New bob on Mac**`"]
  end
  TODAY ~~~ NEXT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class C1,C2,R2 focus
  class M1 risk
  class B1,B2 outcome
  style TODAY fill:none,stroke:#C0392B
  style NEXT fill:none,stroke:#3B78C2
```

*Moving the compile off the Mac removes the memory problem: the Mac only downloads a file.*

1. **Today: use the stopgap.** Run the command above, close memory-heavy apps first, and
   avoid installing while Swift builds are running. The first install after switching is a
   full rebuild; the savings start with the second. I have not timed it on the Mac.
2. **Next: ship prebuilt Mac binaries.** Add a workflow that builds `master` for
   `aarch64-apple-darwin`, and make `just install` on the Mac fetch the newest one.
   - The release workflow already builds this binary. It took 23 minutes in each of the
     last two releases, so the Mac would trail `master` by at least that long.
   - Let a running build finish when a new commit lands. The main CI workflow does not:
     10 of its last 12 `master` runs were cancelled.
   - Publish these as build artifacts, not versions, so the daily release train is
     unaffected (`decisions:bob-cli-releases-ride-a-daily-train`).
3. **Later: split `bob_cli` into several crates.** This is the lasting cure, and it should
   help Linux and CI too. Memory runs at about 6.7 GB per million lines, so a crate under
   600,000 lines should stay near 4 GB. The largest candidates are `highlights_ref`
   (200,000 lines) and the three main `capture` modules (265,000). I have not checked how
   tangled their dependencies are, so size this work before committing to it.

Do not make LTO-off permanent on the Mac. It slowed vault scans by 11–17% and one capture
parse from 11.2 to 12.3 ms, and capture has latency budgets
(`decisions:capture-keystrokes-have-latency-budgets`).

## What I ruled out

| Suspect | Finding |
| --- | --- |
| A bad recent commit | Full builds of Dec 18 and Dec 21 code cost nearly the same CPU: 1,477 s and 1,517 s |
| Compiler upgrade | Rust 1.95.0 for every recorded install |
| Build settings | The install profile has not changed since October 28 |
| Dependencies | The Mac spent no time on them in today's installs |
| Lost build cache | Seen only on Linux, where temp cleanup removes it; costs about 30 s |

## How this was measured

- **Install times** come from the installer's own log, `runs.jsonl`, on each machine. They
  count successful installs that spent over a minute compiling `bob_cli`.
- **Memory and CPU** come from test builds on the Linux server with 8 jobs, matching the
  Mac's core count. Each setting was built once or twice. The Mac's live 8.9 GB reading
  agrees with them. GB means GiB throughout.
- **Noise:** the server was busy, so compare CPU seconds, not wall time. The
  `opt-level=1` peak excludes swap, so the true figure may be slightly higher.
- **`bob` speed** was measured on Linux with `scripts/dev/bench_scans` (7 runs) and
  `scripts/dev/bench_capture` (9 runs). Two other capture tests timed out.
