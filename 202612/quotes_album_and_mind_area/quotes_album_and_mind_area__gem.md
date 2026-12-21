# Migrating `~/bob/quote.md` to a Root Album & Auditing Missing Bob Areas

**Date:** 2026-12-21  
**Task:** `~/bob/bob.md#^quotes-album` (*"Migrate the ~/bob/quote.md file to a new root album!"* + *"Think hard about whether or not a new area note is justified (I've been thinking that I may be missing one or two for a while now) and add one or two if you are confident in them."*)  
**Scope:** Bob vault (`~/bob/`), `bob-cli`, `bob-plugins` (`bob-ledger-tools`), and `bob-mac-capture` (read-only contract verification; **zero code changes required**).  
**Governing Decisions Cited:** `decisions:root-albums-hang-from-vault-root`, `decisions:areas-hang-from-the-vault-root`, `decisions:vault-root-is-path-canonical`, `decisions:album-choice-field-rules`, `decisions:album-choices-carry-descriptions`, `decisions:album-fields-carry-descriptions`, `decisions:album-tracks-are-stored-projections`, `decisions:album-subtracks-nest-by-choice-parent`, `decisions:record-plus-names-a-sibling`, `decisions:record-section-bullets-select-record-h2s`, `decisions:theme-hue-is-config-pin-exempt-area-hash`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:card-editors-cover-authored-type-fields`.

---

## Executive Verdict

**Yes — migrate `~/bob/quote.md` to a new root album (`quotes.md`), AND add two top-level areas (`mind` and `home`) first.**

The two halves of `^quotes-album` are not independent:

1. **Without a `mind` area, making quotes a root album is a bad fit.** Under `decisions:root-albums-hang-from-vault-root`, `parent: "[[root]]"` strictly requires a scalar `area` field (`values: area`, `required: true`, no `default:`). Auditing all **37** quotes in `~/bob/quote.md` against the current 6 top-level areas (`body`, `cash`, `dev`, `gtd`, `job`, `love`) shows that **27 of 37 quotes (73%)** — philosophy, wisdom, epistemology, strategy, and society/politics (Buddha, Einstein, Feynman, MLK, Mark Twain, Robert Greene, Blaise Pascal, Benjamin Franklin, Erik Voorhees, etc.) — have **no honest home** in the current area forest. Forcing a root album without `mind` would repeat the exact distortion that `^root-albums` was designed to fix.
2. **With `mind` added, `quotes` has the exact same cross-area shape as `podcasts`.** `podcasts` is 73% `dev` (11/15) and 27% across `gtd` / `fun` / `mind`; `quotes` is 73% `mind` (27/37) and 27% across `gtd` (3), `dev` (2), `love` (2), `fun` (2), and `family` (1). Making `quotes` a root album keeps one capture route (`@quotes/`), surfaces domain-specific quotes as `🌳 ROOT` slices on every Area Card, and lets `walk_by` default cleanly to `area`.
3. **A full-vault audit proves two top-level areas are genuinely missing — `mind` and `home` — and no more.** Both already exist as orphaned Zorg Horizon-2 files (`~/bob/mind.md`, `~/bob/home.md`), both have clear, active refugees across tasks, albums, podcasts, and notes today, both slot cleanly into Bob's unused top-level palette hues (`violet` and `orange`) with zero hue collisions, and together they complete a crisp 8-area MECE life map (`body`, `mind`, `love`, `home`, `cash`, `dev`, `job`, `gtd`).
4. **Zero `bob-cli`, `bob-plugins`, or `bob-mac-capture` code changes are needed.** Every required capability (`root_albums_v1`, `album_area_field_v1`, `album_tracks_v1`, `album_choice_descriptions_v1`, `album_field_descriptions_v1`, `record_values_v1`, `record_walk_groups_v1`) is already shipped and active on the live vault (proven by `podcasts.md` and `question.md`).

---

## 1. Critique of the Plan: Is This Actually a Good Idea?

Before jumping to implementation, it is worth pressure-testing whether turning a 192-line Markdown quotes file into a multi-file root album is genuinely better — or just over-engineering a simple commonplace file.

### 1.1 Where the Plan Wins

1. **Real, verified capture friction.** Git history on `~/bob/quote.md` shows why this task was created 35 minutes after adding `^dirt-flowers-garden` on 2026-12-21:
   - Today (`86c4d0502` → `401aa69e8`), Bryan had to open `quote.md` by hand, append a `> [!quote]` callout (first saving with a broken newline, then fixing it a minute later), and invent a manual `^block-id`.
   - On 2026-12-17 (`ddff68d86`), he first captured `QUOTE: "Has a tyranny ever been imposed dressed in any fashion but safety."` into Google Keep (`gkeep_inbox.md`) and later transcribed it manually into `quote.md`.
   - Earlier (`done/gkeep_inbox_done.md`), `"We teach best what we most seek to learn. Quote for blog."` died in Google Keep without ever making it into `quote.md`.
   - A Bob album replaces all of that with one capture gesture (`Name @quotes/` or `.1quo`), automatic slugging, field completion (`theme`, `area`, `by`, `source`), dated `## Notes`, and zero manual callout formatting.
2. **The data is already record-shaped.** Every single one of the 37 entries in `~/bob/quote.md` already has a curated handle (`^drown-in-river`, `^satisficing`, `^dirt-flowers-garden`), a single-paragraph quote body (**0 of 37** are multi-paragraph quotes — every extra line is attribution, source, URL, or commentary), structured provenance (31/37 name a speaker or work; 11/37 carry commentary or links; 4/37 carry URLs), and currently hangs from dead Zorg file `parent: "[[mind]]"` (`mind.md` → `h2_role`), making `quote.md` invisible from `root.md` and every Area Card.
3. **Bob's album projection engine has a built-in superpower for quotes.** In `src/native/albums/projection.rs` (`featured_keys`) and `src/native/albums/track_render.rs` (`render_featured`), Bob automatically promotes the first non-list, non-suggest `Text` field whose longest album value is `>= 80` characters to the album's **featured field** — and renders it literally as `> [!quote] <Label>` on generated Track pages and printed Album/Track Editions (`bob ref create`). Quotes fit this mechanism like a glove.

### 1.2 Five Genuine Weaknesses & Risks (and How to Handle Them)

An honest critique must name the real costs of moving from one file to a root album:

| # | Weakness / Tension | Concrete Evidence | Design Response |
| --- | --- | --- | --- |
| **1** | **Required `area:` creates capture friction and lies on 73% of quotes if no new area exists.** | `decisions:root-albums-hang-from-vault-root` makes scalar `area` (`values: area`, `required: true`, no `default:`) mandatory. 27/37 quotes do not belong in `body`, `cash`, `dev`, `gtd`, `job`, or `love`. | **Promote `mind` to a top-level Area first.** `mind` honestly covers the 27 wisdom/philosophy/society quotes while `gtd`, `dev`, `love`, `fun`, `family` get honest slices. If Bryan rejects `mind`, do **not** make quotes a root album. |
| **2** | **Fragmenting 37 short lines across 37 files hurts "scroll-and-enjoy" browsing.** | Median quote length in `quote.md` is 84 chars (min 29, max 540). Opening 37 files one-by-one is worse than scrolling one commonplace book. | **Combine two Bob surfaces:** (a) include `quote` in `index_facets: [by, quote]` so `quotes.md` stays scannable inline (matching `question.md`, `word_of_the_day.md`, `sase_blog_zettel.md`), **and** (b) add a 4-choice `theme` field so `bob albums sync` compiles 4 scrollable commonplace-book **Track pages** (`quotes/tracks/theme/*.md`) with native `> [!quote] Quote` callouts and `## Notes` commentary. |
| **3** | **Loss of `![[quote#^<block-id>]]` Obsidian transclusion.** | `quote.md` line 7 explicitly promises `![[quote#^<block-id>]]`. Obsidian embeds (`![[quotes/slug]]`) do **not** render YAML frontmatter, and Record Card stays off in embeds (`bob-plugins/docs/record-card.md`). | **Empirically low cost today:** vault-wide `rg` confirms **0** notes currently embed or link any `quote#^<block-id>`. Storing `quote:` in YAML frontmatter unlocks capture, Record Card, `.base`, `[!records]`, Tracks, and Editions — far more value than unused embeds. Explicitly accept this trade-off (and never duplicate quote text in both YAML and body, which drifts and double-renders on Tracks). |
| **4** | **Capture requires inventing a short Title on line 1 (`Title @quotes/`).** | Unlike restaurants or movies, quotes do not have an intrinsic proper name. | **Already Bryan's habit:** every quote in `quote.md` already has an invented 2–4 word block ID (`^drown-in-river`, `^dirt-flowers-garden`). Converting those handles to short `title:` values adds zero new mental work and makes links/walks readable. |
| **5** | **`quote.md` carries 133 legacy Zorg `[[quote]]` tag backlinks and `me.md` (`parent: [[quote]]`).** | Vault scan: 133 files link `[[quote]]` (33 `_generated/`, 22 `ref/zorg/`, 75 other Zorg `lit/*`, 3 `ref/ai/*`, plus `quote.md` itself). They used `[[quote]]` as a Zorg `#quote` tag, not links to this collection. Also `me.md` has `parent: [[quote]]`, which would trigger `album_child_reparent/info` on `bob albums check`. | **Name the new album `quotes.md` (plural)** — matching `adventures`, `movies`, `podcasts`, `subscriptions`, and the task ID `^quotes-album` — and retire `quote.md` to a 6-line pointer stub (exact precedent: `word_of_day.md` → `word_of_the_day.md`). |

### 1.3 Alternative Approaches Considered (and Why They Lose)

1. **Keep `~/bob/quote.md` as a single Notebook (`type: "[[notebook]]"`, `parent: "[[mind]]"`):**
   - *Pros:* Zero file fragmentation; preserves `![[quote#^id]]` embeds; quick capture via `@quote` note bullets.
   - *Why rejected:* Notebooks hold only plain note bullets (`decisions:notebook-routes-write-notes`) — no structured `by`/`source`/`url`/`theme`/`area` properties, no Obsidian Bases (`.base`) filtering by author/source/area, no `🌳 ROOT` slices on Area Cards, no per-theme Track pages, and no `> [!quote]` formatting from capture. It solves quick capture only half-way and ignores every advantage Bryan built into Bob albums.
2. **Make `quotes` a regular album owned by `[[mind]]` instead of a root album:**
   - *Pros:* Drops the mandatory `area:` prompt on capture; zero risk of agonizing over `area:` for an ambiguous aphorism.
   - *Why rejected (contingent on adding `mind`):* `dev`, `gtd`, `love`, `fun`, `family` (and future `job`, `body`, `cash`, `abby`) lose `🌳 ROOT` slices for their own quotes (27% of the collection today — the exact same cross-area share as `podcasts`). However, **if Bryan decides NOT to add `mind`**, a regular album (or keeping `quote.md`) beats a distorted root album.
3. **Make `quotes` a root album with NO `Choices` field (only `area`, `quote`, `by`, `source`, `url`):**
   - *Pros:* Saves one field during capture.
   - *Why rejected:* `decisions:root-albums-hang-from-vault-root` keeps `tracks:` strictly `Choices`-only (`values: area` generates no track pages). Without a `Choices` field, `quotes.md` collapses into an ungrouped flat list, `quotes/tracks/` generates **zero** commonplace-book reading pages, and Area Card slice rows lose their lead chip. A tight 4-choice `theme` field (single digit `1`–`4` in pickers) buys massive browsing value for negligible friction.
4. **Use `always_sets: [area]` on `theme` (like `question.md`):**
   - *Why rejected:* On `question.md`, `topic: paperclip` is a concrete project/interview that deterministically implies `area: "[[dev]]"`. Quote themes genuinely cross-cut areas (`wit` spans `dev`, `love`, `fun`, `family`; `craft` spans `dev`, `gtd`, `mind`). Wiring `always_sets: [area]` would either lock records into wrong areas (`record_rule_locked`) or force awkward Cartesian themes (`dev_craft`, `gtd_craft`). Keep `theme` and `area` orthogonal (like `podcasts.md`'s `status`/`category` + `area`).

---

## 2. Deep Area Audit: Are 1 or 2 New Area Notes Justified?

Bryan's sub-requirement asks us to *"Think hard about whether or not a new area note is justified (I've been thinking that I may be missing one or two for a while now) and add one or two if you are confident in them."*

To avoid creating GTD "hideouts" (ironically captured in `~/bob/lit/podcasts.md`: *"Too many categories can result in hideouts"*), every candidate area was tested against **five strict criteria**:
1. **Ongoing responsibility with no end state** (`~/bob/area.md` contract).
2. **Concrete live refugees** across tasks, albums, podcasts, questions, books, and notes in `~/bob/`.
3. **Crisp, non-overlapping boundary** with the 6 existing top-level areas (`body`, `cash`, `dev`, `gtd`, `job`, `love`).
4. **Operational fit in Bob** (`values: area` slices, 8-hue palette, `@5`/`@7` route scopes, `Root Card` LIFE row, `bob stats`).
5. **Active ongoing use** (not a dead Zorg relic).

### 2.1 Audit of the Current 6 Top-Level Areas (18 Total)

Currently `root.md` hosts 6 top-level areas:

| Area | Hue | Role Today | Where It Is Currently Straining |
| --- | --- | --- | --- |
| `body` | `green` | Health, doctors, meds, fitness, grooming, food (`eat`) | Absorbing non-body orphans: `Meditate!`, `Put all clothes away!` (and done: `Laundry!`, `Buy new joggers!`) |
| `cash` | `magenta` | Money, accounts, subscriptions, taxes (`recur`, `subscriptions`) | **Heavily polluted by non-financial household/stuff chores:** `Clean out book bag`, `Replace watch batteries`, `Sync watches`, `Put Fantasy Island cards somewhere safe`, `Buy Kirkland paper towels`, `Buy portable chair`, `#home BUY new dryer!`, `Take slim jims downstairs and move watch/gel to bathroom`, plus done: `Finish darks!`, `Put umbrella on its side!`, `Find wallet!`, `Buy a new microwave!` |
| `dev` | `blue` | Software projects (`bob`, `sase`), tooling, `athena`, Mac, network | Cleanest area (43 projects, 18 notebooks); only minor gadget leakage (`Change your phone screen protector!`) |
| `gtd` | `grey` | Productivity practice, reviews, Pomodoros, inboxes (`gtd_daily`, `inbox/*`) | Absorbing general life reflection & books: `Describe your perfect day/week!` (*"envision my life if I had all the money in the world"*), `book_four_thousand_weeks`, `book_algorithms_to_live_by` |
| `job` | `aqua` | Job search, recruiters, applications, interviews | Clean and focused |
| `love` | `yellow` | Family & relationships (`abby`, `family`, `fun`, `kelly`, `vacation`, `word_of_the_day`) | `fun` is absorbing non-leisure orphans: `Add "Bugyi Consitution" note!`, `podcasts/ted_radio_hour` (`category: ideas`); `love` holds `^define-album` (*"Migrate `[[define]]` out of `[[word_of_the_day]]`"* — general vocabulary from technical/reading books) |

Meanwhile, Bryan's historical Zorg Horizon-2 map (`~/bob/h2_role.md`) had **7 roles**: `#body`, `#dev`, `#love`, `#fun`, **`#mind`**, **`#own`** (containing `#home`, `#car`, `#cash`, `#clean`, `#cloth`, `#laundry`, `#trash`), and **`#soul`**. When Bryan migrated to Bob Areas, `#gtd` was carved out of `#mind`, `#cash` was carved out of `#own`, `#fun` moved under `#love`, and the remaining core of **`#mind` (+ `#soul`)** and **`#home` (house/car/belongings from `#own`)** were left behind as orphaned Zorg files!

### 2.2 Strong Recommendation: Add Exactly TWO Top-Level Areas — `mind` and `home`

#### New Area #1: `mind` (`parent: "[[root]]"`, `color: violet`) — **Confidence: Very High (9.5/10)**

- **Summary:** `"Mental capital: reading, learning, ideas, philosophy, reflection, mindfulness, and worldview."`
- **Boundary:** Classic clean split with `body` (physical health) and `gtd` (productivity *machinery*). `mind` owns *what you think, learn, read, reflect on, and believe* — books outside dev/gtd, philosophy, mindfulness/meditation, personal principles, general vocabulary, worldview, and big-picture life reflection. It also cleanly absorbs Zorg's sparse `#soul` (`soul.md`, `lit/what_buddha_taught.md`) without creating a separate near-empty area.
- **Verified live refugees ready to move in:**
  - **27 of 37 quotes (73%)** in the new `quotes` root album (currently `quote.md` already declares `parent: "[[mind]]"`).
  - **`podcasts/ted_radio_hour.md`** (`category: ideas`), which was awkwardly forced into `fun` during the 2026-12-19 migration (`choice_field_rules_and_root_albums__final.md` Open Question 2).
  - **`question.md`** general/ideas questions (when Bryan created `question.md` on 2026-12-18, he manually invented an `ideas` topic specifically because none of the 6 areas covered it).
  - **Active/blocked tasks currently misfiled:** `body#^meditate` (*Meditate!*), `gtd#^describe-perfect-day` (*Describe your perfect day/week!*), `fun` (*Add "Bugyi Consitution" note!*), and potentially `love#^define-album` (general vocabulary album from *GTD*, *How to Read a Book*, *A System for Writing*, *Effective Java*).
  - **Existing Zorg/reference notes:** `mind.md` (convert in place; archive its 3 Zorg bullets to `legacy_mind.md` notebook per the 2026-11-10 convention), `12qs.md` (Feynman's 12 Favorite Problems), `lit_notes.md`, `me.md`, future non-GTD/non-dev `book_*` projects (e.g., `book_ideas.md` lists *Tao Te Ching*, *The Way of the Superior Man*, *Circe*).
- **Bob operational fit:**
  - Hue `violet` is unused by any top-level area (currently only sub-area `meet_inbox` uses `violet`).
  - Route scopes: `@7mi` / `@5mi` (note `@7m` is already shared by `mac_inbox` and `meet_inbox`; zero open projects start with `m`).
  - Leave `task_type` unset (so tasks don't falsely inherit `READ` on `Meditate!` or `Bugyi Constitution`).

#### New Area #2: `home` (`parent: "[[root]]"`, `color: orange`, `task_type: CHORE`) — **Confidence: High (8.5/10)**

- **Summary:** `"House, car, physical belongings, upkeep, cleaning, supplies, and household errands."`
- **Why top-level (not under `cash` or `love`):**
  - Not `cash`: Putting laundry, wind-proofing the patio umbrella, fixing a blown-out car tire, cleaning a book bag, and an electrician's contact under "Money, purchases, and paperwork" is the exact distortion currently cluttering `cash.md` (~40% of `cash.md`'s 21 open/blocked tasks are household/belongings chores, not finance!).
  - Not `love`: `love` is people & relationships (Kelly, Abby, dogs, extended family, fun, trips). Maintaining a house in Cranford, a Honda Civic, appliances, clothes, and physical stuff is stewardship of physical environment/possessions — distinct from relationships.
  - Why `home` instead of `own`: `cash` is already a mature top-level area (`+cash`, `bank.md`, `subscriptions`, `recur`, `taxes`) and should stay untouched. `home` is shorter, warmer, matches Bryan's own `#home` tag (`cash.md`: `#home BUY new dryer!`), and matches existing `~/bob/home.md`.
- **Verified live refugees ready to move in:**
  - **From `cash.md` (8 open/blocked + 1 recent done):** `^clean-out-bookbag` (*Clean out book bag*), `^replace-watch-batteries`, `^sync-watches-app`, *Put Fantasy Island cards somewhere safe!*, *Buy Kirkland paper towels once I have a job!*, `^portable-chair` (*Buy a portable chair or stool!*), `#home BUY new dryer!`, and recent done `^slim-jims-and-bathroom`, `^laundry-darks`, `^put-umbrella-on-side`, `^find-wallet`, `^new-microwave`.
  - **From `body.md`:** `^put-clothes-away` (*Put all clothes away!* — resolves the split where laundry/clothes bounce between `body` and `cash`).
  - **From `gkeep_gdocs_inbox_dump.md`:** `#car Get blown-out tire fixed` (literally the **one remaining untriaged task** in the entire Google Keep dump!).
  - **From `gkeep_inbox.md`:** *Buy more socks*.
  - **From `dev.md`:** *Change your phone screen protector!* (optional; physical gear maintenance).
  - **Existing Zorg household notes:** `home.md` (Cranford mortgage date `2023-06-30`, Wilkinson & Sons electrician `(908)-868-5490` — keep in `## Notes` just like `body.md` keeps `MY DOCTOR` / `MY BARBER`, and archive the Zorg renovation bullet to `legacy_home.md`), `car.md` (Honda Civic detailing), `grand_sanitation.md` (trash service), `lost_and_found.md` (inventory of spare car keys, tools, EZ-Pass, wedding ring folder), `home_ticks.md`.
- **Bob operational fit:**
  - Hue `orange` is **completely unused** by any area in the vault!
  - Route scopes: `@7h` and `@5h` expand uniquely to `@home` in **one letter** (zero areas or open projects start with `h`!).
  - Set `task_type: CHORE`. Do **not** set both `offclock: true` and `offclock_types:` (avoid the `note_offclock_shadowed` warning currently firing on `body.md` and `love.md`); either omit `offclock` (matching `cash.md`) or set `offclock: true` if household chores are off-clock by default.
  - Confirmed via `rg` across `bob-cli/src/` and `bob-plugins/plugins/`: zero production code special-cases `home.md` or `mind.md`.

### 2.3 Resulting 8-Area Life Map & Palette Fit

```text
root.md
├── body  ● green    Health & self-care: doctors, meds, fitness, grooming, food
├── cash  ● magenta  Money, accounts, subscriptions, taxes, paperwork (↳ recur)
├── dev   ● blue     Software projects (bob, SASE), tooling, athena, Mac, network
├── gtd   ○ grey     GTD practice: planning, reviews, Pomodoros, inboxes (↳ gtd_daily, inbox/*)
├── home  ● orange   House, car, belongings, upkeep, cleaning, supplies, errands      [NEW]
├── job   ● aqua     Job search: recruiters, applications, interviews, follow-ups
├── love  ● yellow   Relationships: Kelly, Abby, dogs, family, fun, trips (↳ 5 areas)
└── mind  ● violet   Mental capital: reading, learning, ideas, philosophy, reflection [NEW]
```

Every single one of the **7 colored top-level areas gets a unique slot from Bob's 8-hue palette** (`red` stays free!), `gtd` remains muted `grey`, and `Root Card` LIFE row grows gracefully from 6 to 8 chips. Note that `bob` dynamically reads all areas from `AreaGraph` (`decisions:areas-hang-from-the-vault-root`); neither `bob-cli` nor `bob-plugins` hardcodes 6 areas (only prose in `docs/areas.md` line 32 says "the six top-level areas" descriptively). Neither `mind` nor `home` needs a `+mind`/`+home` SASE repo unless Bryan later wants dedicated agent workspaces (just as `gtd` has no `+gtd` SASE project).

### 2.4 Candidate Areas Explicitly Evaluated and Rejected

| Candidate | Why Rejected |
| --- | --- |
| **`world` / `politics` / `civic`** | Triggered only by ~6 political/society quotes in `quote.md` + 1 cancelled podcast ref. **0** active tasks, **0** projects, **0** notebooks, **0** ongoing responsibilities. Would become an instant GTD hideout; those quotes belong in `mind` (`theme: power`). |
| **`soul` / `spirit`** | Existed in Zorg `h2_role.md`, but has only `soul.md` + `lit/what_buddha_taught.md`, 1 task (`Meditate!`), and 2–3 quotes. Folds cleanly into `mind` without diluting `root.md`. |
| **`learn` / `reading` / `books`** | Too narrow — excludes meditation, personal constitution/values, life reflection, and resilience quotes. `mind` subsumes reading/learning naturally and mirrors `body`. |
| **`self` / `life`** | Too vague; overlaps `body`, `gtd`, `home`, and `mind` and degrades into a miscellaneous catch-all. |
| **`write` / `blog`** | All active writing (`sase_blog`, `why_sase`, `sase_blog_zettel`) lives squarely inside `dev` / `sase`. Premature until non-dev writing exists. |
| **Promoted `fun` (moving `fun` out of `love` to top-level)** | Worth noting that solo fun (surfing, video games, `funny.md`) sits slightly awkwardly under `love`, but moving `fun` adds churn outside this task's scope and `movies`/`tv` are mostly shared with Kelly/Abby. Leave `fun` under `love` for now. |

---

## 3. Justified Adjustments to the Requirements

Calling out every deliberate adjustment to the literal wording of `^quotes-album`:

1. **Add TWO top-level areas (`mind` and `home`), not just one for quotes.**
   - *Why:* `mind` directly unlocks `quotes` (27/37 records) + `podcasts/ted_radio_hour` + `question` ideas + reflection/meditation tasks; `home` independently resolves the biggest live taxonomy leak in the vault (~10 non-financial household/car/clothes tasks currently dumped into `cash.md`, `body.md`, and `gkeep_gdocs_inbox_dump.md`). Bryan explicitly noted *"I've been thinking that I may be missing one or two for a while now"*.
2. **Use stem `quotes.md` (plural) and retire `quote.md` to a pointer stub, rather than converting `quote.md` in place.**
   - *Why:* Keeps the new album free of 133 unrelated Zorg `[[quote]]` tag backlinks (`lit/*`, `ref/zorg/*`), prevents `album_child_reparent/info` warnings on `me.md` (`parent: [[quote]]`), matches plural vault albums (`adventures`, `movies`, `podcasts`, `subscriptions`) and the task's own ID `^quotes-album`, lets `bob albums create root quotes` run cleanly, and follows the exact precedent of `word_of_day.md` → `word_of_the_day.md`. *(If Bryan strongly prefers zero stubs and singular `@quote/` symmetry with `@question/`, in-place conversion of `quote.md` is trivial — just reparent `me.md` to `[[mind]]` too.)*
3. **Add a 4-choice `theme` field (`wisdom`, `craft`, `power`, `wit`) with `tracks: true` (default) and `index_facets: [by, quote]`.**
   - *Why:* Because `values: area` does not generate track pages (`decisions:root-albums-hang-from-vault-root`), a Choices field is the **only** way to retain a scrollable commonplace-book reading experience via Bob's stored Track pages (where `quote:` renders natively as `> [!quote] Quote`!) and grouped `[!records]` sections. Meanwhile, leaving `walk_by` omitted lets `]n`/`[n` walk by `area` (`root_default`), giving Bryan two orthogonal browsing axes (theme in index/tracks, area in walks/Area Cards).
4. **Do NOT use `always_sets: [area]` on `theme`.**
   - *Why:* Unlike `question.md`'s project-bound `topic` field, quote themes cross-cut life areas. Keep `area` explicitly selectable per quote (matching `podcasts.md`).
5. **Fold `~/bob/funny.md` (1 quote: *"Moister than an oyster."* from `[[tv/the_studio]]`) into `quotes` and retire it to a stub (optional, recommended).**
   - *Why:* `quote.md` already holds comedic one-liners (`^dekoi`, `^pobodys-perfect`, `^love-is-like-a-fart`, `^woo-hoo-mountain-dew`). Maintaining a separate 7-line `funny.md` file alongside a root `quotes` album with a `😄 Wit & Quips` theme is pure duplication.
6. **Triage 3 border-case entries + fix 6 data-hygiene bugs during migration (instead of blindly copying noise).**
   - *Border cases to decide:*
     - `^books-are-useful`: placeholder stub (*"Quote about why books are useful (too lazy to find it in the podcast)"*) — not an actual quote; recommend converting to a quick task in `mind.md` or dropping (or keeping only if Bryan looks up the actual quote).
     - `^trump-lost-2020`: 540-char factual summary paragraph from Readwise, not a traditional quote — still valid as a record (`theme: power`, `area: [[mind]]`, `url: https://read.readwise.io/...`) if Bryan wants to keep it for reference, or better kept as a note/ref.
     - `^wabi-sabi`: a concept definition (*"Wabi-sabi is a traditional Japanese worldview..."*), not a quote — fits `quotes` loosely (`theme: wisdom`, `area: [[mind]]`) or belongs in `word_of_the_day` / future `define` album (`love#^define-album`).
   - *Hygiene fixes during migration:*
     - Fix dead link `[[eat#hop]]` → `[[eat/hop_hing|Hop Hing]]` (`^genius-enthusiasm`).
     - Fix unresolved bare `[[twit]]` → `[[podcasts/twit|This Week in Tech]]` (`^wabi-sabi`, `^bitter-batter`).
     - Link `Abbott Elementary` → `[[tv/abbott_elementary|Abbott Elementary]]` (`^dirt-flowers-garden`) and `The Studio` → `[[tv/the_studio|The Studio]]` (`funny.md`).
     - Fix spelling typos: `titantic` → `Titanic` (`^deck-chairs-on-titanic`) and `Excercise` → `Exercise` (`^exercise-discipline-affection`).
     - Normalize Zorg `%person` tags in `by:`: `%yeats` → `W. B. Yeats`, `%feynman` → `Richard Feynman`, `%joshuai` → `Joshua I.` (or preserve `%joshuai` if Bryan prefers), and drop literal `UNKNOWN` on `^founders-vs-followers` (leaving optional `by` blank).
     - Split inline Markdown links on `^tyranny-dressed-as-safety` into `by: "Erik Voorhees"`, `source: "[[podcasts/ai_daily_brief|The AI Daily Brief]]"`, `url: https://x.com/ErikVoorhees/status/2132335280476795035`, with the Beehiiv link in `## Notes`.
   - *Do NOT migrate `lit_notes.md` or `ref/zorg/*` inline `[[quote]]` bullets* (out of scope; those are historical book-reading citations). Optionally review `me.md` (3 of Bryan's own aphorisms) separately — either reparent `me.md` to `[[mind]]` or fold them in with `by: "Bryan Bugyi"`.
7. **Accept the transclusion trade-off explicitly (store `quote:` in YAML frontmatter only).**
   - *Why:* 0 existing `![[quote#^...]]` embeds exist anywhere in `~/bob/`. Storing `quote:` in frontmatter is required for `.base`, `[!records]`, Record Card editing, capture validation, and Track `> [!quote]` rendering; duplicating it in the body breaks single-source-of-truth and double-renders every Track page.
8. **Run migration record writes with `env -u SASE_AGENT_NAME -u AI_AGENT`.**
   - *Why:* `~/.config/bob/config.yml` sets `agent.name_env: [SASE_AGENT_NAME, AI_AGENT]`. On a `dated_notes: true` album, any migrated commentary bullet written via `bob records new` by an agent without unsetting those env vars will be falsely stamped `· 🤖 <host>.<agent>` as if an agent authored Bryan's historical notes (`docs/records.md#agent-signed-notes`).

---

## 4. Recommended Album Schema & Design (`~/bob/quotes.md`)

### 4.1 Complete Frontmatter Schema

Every field and choice carries a plain-text sentence ≤ 140 chars (`decisions:album-fields-carry-descriptions`, `decisions:album-choices-carry-descriptions`), `quote` is the sole non-suggest long `Text` field (guaranteeing automatic `> [!quote] Quote` featured rendering on Tracks and Editions), and `walk_by` is omitted so root-album default `area` walking activates automatically (`decisions:root-albums-hang-from-vault-root`).

```yaml
---
parent: "[[root]]"
type: "[[album]]"
title: Quotes
summary: Memorable quotes, aphorisms, and lines worth keeping across every area of life.
emoji: 💬
index_facets:
  - by
  - quote
record:
  noun: quote
  label: Quote
  dated_notes: true
  fields:
    theme:
      label: Theme
      description: The main lens of the quote; pick Wit when humor is the whole point.
      required: true
      values:
        wisdom:
          label: 🧭 Wisdom
          description: How to live, endure, and stay grounded: mindset, resilience, character, and perspective.
        craft:
          label: 🛠️ Craft & Action
          description: Thinking, writing, habits, decisions, focus, and getting work done well.
        power:
          label: ⚖️ Power & Society
          description: Politics, incentives, persuasion, secrecy, institutions, and how groups behave.
        wit:
          label: 😄 Wit & Quips
          description: Jokes, puns, one-liners, and memorable sayings saved because they make you laugh.
    area:
      label: Area
      description: The life area this quote speaks to most; use [[mind]] for general wisdom, philosophy, or worldview.
      values: area
      required: true
    quote:
      label: Quote
      description: The exact quote text in one plain sentence or paragraph, without surrounding quotes or attribution.
      required: true
    by:
      label: By
      description: Who said or wrote it — person, character, or family member; leave blank for anonymous sayings.
      suggest: true
    source:
      label: Source
      description: Book, show, movie, podcast, or place you heard it; link vault notes like [[podcasts/twit|TWiT]] when one exists.
      suggest: true
    url:
      label: URL
      description: Primary web link for the quote, such as the post, article, or Readwise entry.
      values: url
---
```

### 4.2 How This Schema Behaves Across Every Bob Surface

| Surface | Behavior |
| --- | --- |
| **Quick Capture (`@quotes/` / `.1quo`)** | Type `Title @quotes/`, then `- theme::` (4 choices, 1 keystroke), `- area::` (area picker), `- quote:: ...`, and optional `- by::`, `- source::`, `- url::`, plus any context bullets into `## Notes`. Tested with `bob capture-parse`: straight quotes, colons, em-dashes, and `[[wikilinks]]` inside scalar Text values parse cleanly. |
| **Album Note (`quotes.md`)** | Grouped by `theme` (`> [!records] 37 quotes · 🧭 10 wisdom · 🛠️ 10 craft & action · ⚖️ 12 power & society · 😄 5 wit & quips`), each row showing `[[quotes/stem|Title]] — By · Quote text` with hover `↗` jumps to each theme's Track page. |
| **Track Pages (`quotes/tracks/theme/*.md`)** | 4 compiled commonplace-book pages (`wisdom`, `craft`, `power`, `wit`). Each member renders its metadata line (`↗ Quote · Area · By · Source · Added …`), then `> [!quote] Quote` with the exact quote text, followed by any `## Notes` commentary! Printable cleanly with `bob ref create quotes/tracks/theme/wisdom.md` or `bob ref create quotes.md`. |
| **Record Card & `=` Editor** | Displays clickable `[[wikilinks]]` inside `source:` (verified in `bob-ledger-tools` `242i-plugin-record-sheet-model.js`: `RECORD_SHEET_WIKILINK_RE` parses inline wikilinks in Text fields!), `url:` as clickable anchor, `theme:` chip linked directly to the quote's H2 inside its Track page, `area:` picker with live slice counts, and `quote:` in a soft-line wrapping editor (up to 6 lines). |
| **Record Walk (`[n`/`]n`, `[N`/`]N`)** | `walk_by` omitted → `walk_by_origin: "root_default"` → walks by `area` in `AreaGraph` outline order (`dev` → `gtd` → `love` → `family` → `fun` → `mind`). |
| **Area Cards & Root Card** | `root.md` lists `Quotes` automatically in its derived **Branches** cabinet (no stored `## Albums` on `root.md`). Each occupied Area Card (`mind`, `gtd`, `dev`, `love`, `fun`, `family`, …) paints a render-time `🌳 ROOT` slice row (`27 in Mind / 37`, `3 in GTD / 37`, `2 in Dev / 37`, etc.) without writing to those area notes. |
| **Obsidian Bases (`quotes.base`)** | 4 views: `💬 All Quotes` (grouped by Theme), `🌳 By Area` (grouped by Area), `✍️ By Speaker` (filtered to `by`, grouped by `by`), `🕐 Recently Added` (sorted by `created` DESC). |

---

## 5. Complete 37-Quote (+ `funny.md`) Migration Map

Exact distribution for all 37 existing entries in `~/bob/quote.md`:
- **By `area`:** `mind` **27** (73%), `gtd` **3**, `dev` **2**, `love` **2**, `fun` **2** (+1 with `funny.md` = 3), `family` **1** → **Total: 37** (38 with `funny.md`).
- **By `theme`:** `power` **12**, `wisdom` **10**, `craft` **10**, `wit` **5** (+1 with `funny.md` = 6) → **Total: 37** (38 with `funny.md`).

| # | Old Block ID | Proposed Title (`stem`) | Theme | Area | `by` | `source` | Hygiene / Notes |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `^drown-in-river` | Drown in the River (`drown_in_river`) | `wisdom` | `[[mind]]` | — | `Extraction (2020)` | Clean |
| 2 | `^living-is-hard` | Living Is Hard (`living_is_hard`) | `wisdom` | `[[mind]]` | — | `Loudermilk, S01E10` | Clean |
| 3 | `^injustice-anywhere` | Injustice Anywhere (`injustice_anywhere`) | `power` | `[[mind]]` | `Martin Luther King Jr.` | — | Expand `MLK` (or keep `MLK`) |
| 4 | `^politicians-and-diapers` | Politicians and Diapers (`politicians_and_diapers`) | `power` | `[[mind]]` | `Mark Twain` | — | Clean |
| 5 | `^genius-enthusiasm` | Genius and Enthusiasm (`genius_and_enthusiasm`) | `craft` | `[[mind]]` | — | `[[eat/hop_hing\|Hop Hing]]` | Fix dead `[[eat#hop]]`; note: *"Fortune cookie at [[eat/hop_hing\|Hop Hing]]."* |
| 6 | `^books-are-useful` | *Why Books Are Useful* (`books_are_useful`) | `craft` | `[[mind]]` | `Bob Nystrom` | `Flutter Podcast, Ep. 41` | **⚠️ Stub (not a quote yet):** recommend moving to a task in `mind.md` or looking up the verbatim quote |
| 7 | `^rage-and-serenity` | Between Rage and Serenity (`between_rage_and_serenity`) | `wisdom` | `[[mind]]` | `Charles Xavier` | `X-Men: First Class` | Clean |
| 8 | `^hatred-ended-by-love` | Hatred Ended by Love (`hatred_ended_by_love`) | `wisdom` | `[[mind]]` | `Buddha` | — | Clean |
| 9 | `^honesty-blunt-instrument` | Honesty Is a Blunt Instrument (`honesty_is_a_blunt_instrument`) | `power` | `[[mind]]` | `Robert Greene` | `The 48 Laws of Power` | 476-char single-paragraph quote |
| 10 | `^trump-lost-2020` | *Trump Lost 2020* (`trump_lost_2020`) | `power` | `[[mind]]` | — | `Readwise` | **⚠️ Border-case factual excerpt (540 chars):** `url: https://read.readwise.io/read/01j7d775c7mvm4cqgqqap387rx`; commentary to `## Notes` |
| 11 | `^two-hard-problems` | Two Hard Problems in CS (`two_hard_problems_in_cs`) | `wit` | `[[dev]]` | `Phil Karlton` *(or blank)* | `[[podcasts/talk_python\|Talk Python to Me]]` | Note: *"Episode 404 at ~21:00."* |
| 12 | `^love-is-like-a-fart` | Love Is Like a Fart (`love_is_like_a_fart`) | `wit` | `[[love]]` | — | `[[podcasts/twit\|This Week in Tech]]` | Note: *"I think I heard this quote in a [[podcasts/twit\|twit]] episode?"* |
| 13 | `^skate-to-the-puck` | Skate to the Puck (`skate_to_the_puck`) | `craft` | `[[mind]]` | `Wayne Gretzky` | — | Clean |
| 14 | `^thinking-without-writing` | Thinking Without Writing (`thinking_without_writing`) | `craft` | `[[dev]]` | `Leslie Lamport` | — | Or `[[mind]]` if framed as general writing |
| 15 | `^make-the-iron-hot` | Make the Iron Hot (`make_the_iron_hot`) | `craft` | `[[mind]]` | `W. B. Yeats` | — | Normalize `%yeats` |
| 16 | `^quantity-is-quality` | Quantity Is Its Own Quality (`quantity_is_its_own_quality`) | `power` | `[[mind]]` | — | `Business Insider` | `url: https://www.businessinsider.com/russia-invasion-west-focused-too-much-weapon-quantity-over-numbers-2024-11` |
| 17 | `^questions-without-answers` | Questions Without Answers (`questions_without_answers`) | `craft` | `[[mind]]` | `Richard Feynman` | — | Normalize `%feynman` |
| 18 | `^pobodys-perfect` | Pobody's Perfect (`pobodys_perfect`) | `wit` | `[[fun]]` | `Eleanor` | `The Good Place` | Clean |
| 19 | `^deck-chairs-on-titanic` | Deck Chairs on the Titanic (`deck_chairs_on_the_titanic`) | `power` | `[[mind]]` | — | `[[podcasts/twit\|This Week in Tech]]` | Fix `titantic` → `Titanic`; `url: https://www.quora.com/...`; explanation paragraph to `## Notes` |
| 20 | `^diplomacy-barrel-of-gun` | Diplomacy and the Barrel of a Gun (`diplomacy_and_the_barrel_of_a_gun`) | `power` | `[[mind]]` | — | `[[podcasts/twit\|This Week in Tech]]` | Clean |
| 21 | `^satisficing` | Satisficing (`satisficing`) | `craft` | `[[gtd]]` | — | `The Organized Mind` | 295-char single-paragraph quote |
| 22 | `^follow-the-masses` | Follow the Masses (`follow_the_masses`) | `power` | `[[mind]]` | `Joshua I.` | `Joshua I.'s whiteboard` | Normalize `%joshuai` (or keep `%joshuai`) |
| 23 | `^clever-vs-wise` | Clever vs. Wise (`clever_vs_wise`) | `wisdom` | `[[mind]]` | `Albert Einstein` | `fortune.nvim` | Note: *"Quote-of-the-day from `fortune.nvim` (used by [[nvim_plugins#^z-250418-0v\|dashboard_nvim]])."* |
| 24 | `^dekoi` | Dekoi (`dekoi`) | `wit` | `[[fun]]` | `Joshua I.` | `Joshua I.'s whiteboard` | Clean |
| 25 | `^powerful-habits` | Powerful Habits (`powerful_habits`) | `craft` | `[[gtd]]` | — | `[[old_ref#^one_thing\|The One Thing]]` | Clean |
| 26 | `^indecision-vs-wrong-decision` | Indecision vs. Wrong Decision (`indecision_vs_wrong_decision`) | `craft` | `[[gtd]]` | `Tony Soprano` | `The Sopranos` | Note: *"**Inspired by:** [[work_ref#^z-250721-0v\|decision_frameworks]]"* |
| 27 | `^founders-vs-followers` | Founders vs. Followers (`founders_vs_followers`) | `power` | `[[mind]]` | — | — | Drop literal `UNKNOWN`; note: *"**Inspired by:** [[bobdoto_ref#^z-250319-0f\|bobdoto_comparisons]]"* |
| 28 | `^starving-man-eats-from-floor` | A Starving Man Eats from the Floor (`a_starving_man_eats_from_the_floor`) | `power` | `[[mind]]` | — | `[[podcasts/twit\|This Week in Tech]]` | Clean |
| 29 | `^risks-in-barbed-wire` | Risks in Barbed Wire (`risks_in_barbed_wire`) | `craft` | `[[mind]]` | — | `Black-ish` | Clean |
| 30 | `^exercise-discipline-affection` | Exercise, Discipline, Affection (`exercise_discipline_affection`) | `wisdom` | `[[love]]` | — | `[[goog#^z-241024-0l\|YouTube]]` | Fix `Excercise` → `Exercise`; dog-care order (fits `[[love]]` where `dog` notebook lives) |
| 31 | `^small-minds-great-minds` | Small Minds, Great Minds (`small_minds_great_minds`) | `wisdom` | `[[mind]]` | `Blaise Pascal` | — | Clean |
| 32 | `^secret-between-three` | Secret Between Three (`secret_between_three`) | `power` | `[[mind]]` | `Benjamin Franklin` | `Poor Richard's Almanack` | Note: *"Via [[podcasts/ai_daily_brief\|The AI Daily Brief]]."* |
| 33 | `^wabi-sabi` | *Wabi-Sabi* (`wabi_sabi`) | `wisdom` | `[[mind]]` | — | `[[podcasts/twit\|This Week in Tech]]` | **⚠️ Border-case definition:** fix bare `[[twit]]`; keep here or move to `word_of_the_day` / future `define` |
| 34 | `^bitter-batter` | Bitter to the Batter (`bitter_to_the_batter`) | `wisdom` | `[[mind]]` | — | `[[podcasts/twit\|This Week in Tech]]` | Fix bare `[[twit]]` |
| 35 | `^woo-hoo-mountain-dew` | Woo-Hoo Mountain Dew (`woo_hoo_mountain_dew`) | `wit` | `[[family]]` | `Nona` | — | Clean |
| 36 | `^tyranny-dressed-as-safety` | Tyranny Dressed as Safety (`tyranny_dressed_as_safety`) | `power` | `[[mind]]` | `Erik Voorhees` | `[[podcasts/ai_daily_brief\|The AI Daily Brief]]` | `url: https://x.com/ErikVoorhees/status/2132335280476795035`; Beehiiv link + dates to `## Notes` |
| 37 | `^dirt-flowers-garden` | Dirt and Flowers (`dirt_and_flowers`) | `wisdom` | `[[mind]]` | `Barbara Howard` | `[[tv/abbott_elementary\|Abbott Elementary]]` | Note: *"Played by Sheryl Lee Ralph."* |
| *+1* | `funny.md` | Moister Than an Oyster (`moister_than_an_oyster`) | `wit` | `[[fun]]` | — | `[[tv/the_studio\|The Studio]]` | Optional fold-in; retire `funny.md` to pointer stub |

---

## 6. Recommended Solution & Implementation Blueprint

Execute in **three clean, reversible vault phases** (zero changes needed to `bob-cli`, `bob-plugins`, or `bob-mac-capture`; host currency for `root_albums_v1`, `album_area_field_v1`, and choice/field descriptions is already confirmed live by `question.md` and `podcasts.md`):

### Phase 1 — Promote `mind` and `home` to Top-Level Bob Areas

1. **Archive Zorg notes into legacy notebooks** (matching the 2026-11-10 pattern):
   - Create `~/bob/legacy_mind.md` (`type: "[[notebook]]"`, `parent: "[[mind]]"`, 3 Zorg bullets from `mind.md`).
   - Create `~/bob/legacy_home.md` (`type: "[[notebook]]"`, `parent: "[[home]]"`, Zorg renovation bullet from `home.md`), while preserving the active Cranford mortgage date (`2023-06-30`) and Wilkinson & Sons electrician directly in `home.md`'s `## Notes` (like `body.md`'s `MY DOCTOR` / `MY BARBER`).
2. **Convert `~/bob/mind.md`** to `parent: "[[root]]"`, `type: "[[area]]"`, `color: violet`, `summary: "Mental capital: reading, learning, ideas, philosophy, reflection, mindfulness, and worldview."`, `done_tasks: "[[done/mind_done]]"`.
3. **Convert `~/bob/home.md`** to `parent: "[[root]]"`, `type: "[[area]]"`, `color: orange`, `task_type: CHORE`, `summary: "House, car, physical belongings, upkeep, cleaning, supplies, and household errands."`, `done_tasks: "[[done/home_done]]"`. *(Do not set both `offclock` and `offclock_types`.)*
4. **Sync catalogs and verify:**
   - Run `bob areas check`, `bob areas sync` (updates `root.md`'s `## Areas` callout to 8 top-level areas), and `bob notebooks sync` (populates `## Notebooks` on `mind.md` and `home.md`).
5. **Opt-in refugee tidy pass (recommended alongside or immediately after Phase 1):**
   - `bob records update podcast ted_radio_hour -s area='[[mind]]'` (moves `TED Radio Hour` out of `fun`).
   - Reparent `car.md`, `grand_sanitation.md`, `home_ticks.md`, `lost_and_found.md` to `"[[home]]"`, and `me.md` to `"[[mind]]"`.
   - Move the clearly misfiled tasks listed in §2.2 into `mind.md` and `home.md` via `bob task move`.

### Phase 2 — Create the `quotes` Root Album and Migrate Records

1. **Create the root album:**
   ```bash
   bob albums create root quotes -n quote -t Quotes -e '💬' \
     -s 'Memorable quotes, aphorisms, and lines worth keeping across every area of life.'
   ```
2. **Author the schema from §4.1** on `~/bob/quotes.md` (`dated_notes: true`, `index_facets: [by, quote]`, `walk_by` omitted for `root_default` area walk, `tracks` left at default `true`, and the 6 described fields `theme`, `area`, `quote`, `by`, `source`, `url`).
3. **Upgrade `~/bob/quotes.base`** with the 4 views (`💬 All Quotes`, `🌳 By Area`, `✍️ By Speaker`, `🕐 Recently Added`).
4. **Migrate records cleanly** (running with `env -u SASE_AGENT_NAME -u AI_AGENT` so historical notes are not agent-signed):
   - Create all confirmed records from the §5 table via `bob records new quote` (or staged writes + `bob albums sync`), applying the hygiene fixes from §3.6.
   - Optionally fold in `~/bob/funny.md` (`moister_than_an_oyster`) and retire `funny.md` to a stub.
5. **Retire `~/bob/quote.md`** to a concise pointer stub matching `~/bob/word_of_day.md`:
   ```markdown
   ---
   parent: "[[mind]]"
   summary: "Moved: quotes now live in the quotes root album."
   ---

   Quotes now live in [[quotes]].
   ```
   *(Keeps all 133 legacy Zorg `[[quote]]` backlinks intact with zero broken links and zero `album_child_reparent` warnings.)*

### Phase 3 — Sync & Verification Gate

Run all five read/sync checks and verify **0 errors, 0 warnings**:

```bash
bob areas check
bob notebooks check
bob albums sync
bob albums check
bob records check quotes
```

Spot-check live capture ergonomics with a dry run:

```bash
bob capture --dry-run -- 'Stay Hungry @quotes/
- theme:: craft
- area:: mind
- quote:: Stay hungry, stay foolish.
- by:: Stewart Brand
- source:: Whole Earth Catalog'
```

Verify in Obsidian desktop:
- `root.md` Root Card shows 8 top-level areas in **LIFE** (each with a distinct hue) and `Quotes` in **Branches**.
- `mind.md`, `gtd.md`, `dev.md`, `love.md`, `fun.md`, `family.md` Area Cards paint `🌳 ROOT` slice rows for `Quotes` (e.g., `27 in Mind / 37`) without writing to those area notes.
- `quotes/tracks/theme/{wisdom,craft,power,wit}.md` render each quote as a clean `> [!quote] Quote` commonplace-book chapter.

---

## 7. Open Decisions for Bryan (With Recommended Defaults)

1. **Both new areas (`mind` + `home`) vs `mind` only?** — **Default: Both `mind` (`violet`) and `home` (`orange`).** `mind` is mandatory for `quotes` to work as a root album; `home` independently cleans up ~10 misfiled household/car/clothes tasks currently polluting `cash.md` and `body.md`.
2. **Album stem `quotes.md` (with `quote.md` pointer stub) vs converting `quote.md` in place?** — **Default: `quotes.md` + stub `quote.md`** (keeps 133 Zorg tag backlinks off the album and matches `word_of_day.md` → `word_of_the_day.md`).
3. **What to do with the 3 border-case entries (`^books-are-useful`, `^trump-lost-2020`, `^wabi-sabi`) and `funny.md`?** — **Default:** drop `^books-are-useful` to a task in `mind.md` (not a quote yet), keep `^trump-lost-2020` and `^wabi-sabi` so nothing is lost during migration, and fold in `funny.md`.
4. **Move the misfiled refugee tasks into `mind.md` and `home.md` right away or leave for manual review?** — **Default:** move `podcasts/ted_radio_hour` to `[[mind]]` and reparent the 5 legacy notes immediately; preview the ~13 task moves for a quick thumbs-up before running `bob task move`.
