# Diagrams: bob-cli release train recovery

Mermaid sources for the report's diagram figures. Each restates only what the report
and its phase bead notes say; the sources also live beside their renders in
`figures/*.mmd`, and `data/render_diagrams.sh` regenerates the SVG and PNG files.

```yaml
source: research:202612/bob_cli_release_train_recovery/bob_cli_release_train_recovery.md
producer: bob-cli-us.4
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 3 of 3 Mermaid diagrams"
```

## before-fast-forward

```yaml
anchor: |-
  Until Dec 6, step 3 could only fast-forward
question: |-
  What happened when master moved during the CI gate under the fast-forward-only rule?
illustrates: |-
  On Nov 24 the train planned 2b3817fe; 69e5fcb9 landed during the 42-minute gate, so the bump push was rejected and nothing was tagged.
caption: Before merge-back, one commit landing mid-gate rejected the bump push and dropped the release.
review: "518x238 px, fit 100%; TB orientation after LR commit labels collided; branch renamed release so branch labels do not touch"
```

```mermaid
---
title: "Before: a raced push rejects the version bump (Nov 24)"
accTitle: "Fast-forward-only release on Nov 24, 2026"
accDescr: "The train planned 2b3817fe and ran a 42-minute CI gate. Commit 69e5fcb9 landed on master during the gate, so the release job's fast-forward push of the version bump was rejected and nothing was tagged."
config:
  gitGraph:
    mainBranchName: "master"
    showCommitLabel: true
    rotateCommitLabel: false
---
gitGraph TB:
  commit id: "2b3817fe planned SHA S"
  branch release
  checkout master
  commit id: "69e5fcb9 lands mid-gate"
  checkout release
  commit id: "bump B: push rejected" type: REVERSE
```

## after-merge-back

```yaml
anchor: |-
  The merge-back design
question: |-
  What does the train do now when master moves during the CI gate?
illustrates: |-
  On Dec 6 the bump ce758da7 sits on the tested SHA 73676be1, is tagged v0.7.0, and the merge 3d82320a carries it into master over the raced e2e9705a.
caption: After merge-back, the tag stays on tested content and the merge carries it into a moved master.
review: "495x338 px, fit 100%; commit IDs checked against git log of origin/master"
```

```mermaid
---
title: "After: the bump is tagged, then merged back (Dec 6)"
accTitle: "Merge-back release of v0.7.0 on Dec 6, 2026"
accDescr: "The train planned 73676be1 and ran the full CI gate. Commit e2e9705a landed on master 19 seconds after dispatch. The release job committed the version bump ce758da7 on the planned SHA, tagged it v0.7.0, and merged it into master as 3d82320a."
config:
  gitGraph:
    mainBranchName: "master"
    showCommitLabel: true
    rotateCommitLabel: false
---
gitGraph TB:
  commit id: "73676be1 planned SHA S"
  branch release
  checkout master
  commit id: "e2e9705a lands mid-gate"
  checkout release
  commit id: "ce758da7 bump B" tag: "v0.7.0"
  checkout master
  merge release id: "3d82320a merge-back M"
  commit id: "55c2f49f next landing"
```

## shipping-run

```yaml
anchor: |-
  The release itself
question: |-
  Where did the v0.7.0 run spend its time?
illustrates: |-
  Plan starts four parallel CI jobs; macOS tests (59 min 33 s) set the pace; release waits for all four, merges back, tags; two binary jobs build from the tag.
caption: macOS tests were 59 of the 61 minutes from dispatch to GitHub Release; the release job took 93 seconds.
review: "666x660 px, fit 98.0%; dagre layout; a subgraph version was dropped because Mermaid ignored its direction and overlapped its title"
```

```mermaid
---
title: "Where did the v0.7.0 run spend its 80 minutes?"
accTitle: "Job graph of release run 47672725238"
accDescr: "The plan job took 13 seconds and started four CI jobs in parallel on the planned SHA. macOS tests took 59 minutes 33 seconds and set the pace. The release job started only after all four passed, took 1 minute 33 seconds, and merged the bump back over one raced commit. Two binary jobs then took 8 minutes 34 seconds and 18 minutes 39 seconds."
config:
  layout: dagre
  flowchart:
    rankSpacing: 30
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  PLAN["`**plan** · 13 s<br/>Guard says GO for SHA 73676be1`"]
  PKG["`**package**<br/>3 min 12 s`"]
  LINT["`**lint**<br/>8 min 2 s`"]
  UBU["`**Ubuntu tests**<br/>14 min 49 s`"]
  MAC["`**macOS tests**<br/>59 min 33 s`"]
  REL["`**release** · 1 min 33 s<br/>Waits for all four CI jobs<br/>Merges the bump back over 1 raced commit<br/>Tags v0.7.0; publishes the Release`"]
  BINL["`**Linux binaries**<br/>8 min 34 s`"]
  BINM["`**macOS binaries**<br/>18 min 39 s`"]
  PLAN -->|"starts"| PKG
  PLAN -->|"starts"| LINT
  PLAN -->|"starts"| UBU
  PLAN -->|"starts"| MAC
  PKG -->|"green"| REL
  LINT -->|"green"| REL
  UBU -->|"green"| REL
  MAC ==>|"green last:<br/>critical path"| REL
  REL -->|"build from tag"| BINL
  REL -->|"build from tag"| BINM
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class PLAN,LINT,PKG,UBU,BINL,BINM focus
  class MAC risk
  class REL outcome
```
