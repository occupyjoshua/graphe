# Graphe Design System & UI Craft Blueprint

> **Aesthetic Thesis:** *Editorial Study + Precision Instrument* — a serene, print-grade Scripture reader that expands seamlessly into a keyboard-first, multi-pane study workbench. Built explicitly as the antidote to Logos's ribbon clutter, floating-window chaos, and cramped database grids.

This document serves two purposes:
1. **Implementation blueprint** for `app-gui/` (Blood `pkg/ui` + HarfBuzz + FreeType + Vulkan/Wayland).
2. **Seed curriculum** for a future practical UI Design course — every visual decision below is paired with the underlying design principle (*why* it works) so real Graphe screens and iterations can become interactive lessons.

---

## 1. The Anti-Logos Manifesto (5 Non-Negotiable UX Laws)

| Logos Pain Point | Graphe Rule | Underlying UX Principle |
| :--- | :--- | :--- |
| Every resource spawns its own toolbar, ribbon, link dropdown, and upsell strip | **One Shared Chrome Bar:** A single 36px top bar owns global context, link-set status, and layout switching. Individual panes have *zero* toolbars. | **Signal-to-Noise Ratio & Hick's Law** — fewer simultaneous choices reduce decision friction and keep cognitive load on the text. |
| Scripture shrinks into a noisy spreadsheet cell | **Book First, Always:** Graphe opens as a single centered reading sheet at 58–66 characters per line (**measure**). Study tools appear only when summoned. | **Progressive Disclosure** — hide secondary complexity until user intent demands it. |
| Clicking a word or link spawns floating windows or navigates away | **Anchored Spatial Continuity:** Opening the Study Inspector smoothly narrows the reading column while keeping the active verse pinned at its exact vertical coordinate. | **Spatial Memory** — the brain tracks reading position by page geometry; breaking vertical anchoring destroys flow. |
| Hunting nested menus to jump passages or run searches | **Keyboard-First Command Surface (`Ctrl+K`):** One universal palette handles passage jump (`Rom 8:1`), instant FTS5 search, Strong's lookup (`G3056`), and layout actions in <50ms. | **Speed as a Design Material** — latency breaks thought; zero-latency input turns a tool into an instrument. |
| Visual soup of competing boxes, drop shadows, and harsh borders | **Typography + Tonal Elevation + 1px Hairlines:** Separate surfaces using subtle brightness steps (**tonal elevation**) and quiet 1px **hairlines**, never heavy card boxes or muddy drop shadows. | **Emphasize by De-emphasizing** (*Refactoring UI*) — mute chrome so Scripture owns the highest contrast on screen. |

---

## 2. Progressive Layout Grammar (3 States, One Mental Model)

Graphe never forces users to "manage window layouts" manually. It moves smoothly across three coherent spatial states:

### State 1 — Focus Reader (Default Open State)
- **Geometry:** Full-window desk well hosting one centered reading sheet. Prose sits inside a **58–66ch measure** (roughly 600–680px at 19px serif) with generous horizontal breathing room.
- **Chrome:** Single 36px top bar (`Book Chapter · Pack` breadcrumb left; quiet `Ctrl+K` jump pill center-right; `Split`, `AA` typography, and `Theme` controls muted on far right).
- **Optional Wide-Monitor Marginalia:** On monitors ≥1400px wide, subtle outer-margin **marginalia** (user note ticks, active cross-ref count, or Greek bookmark markers) sit quietly in the right gutter without crowding the text block.
- **No Floating Occlusion:** Unlike web readers that float translucent pills over live text without a **scrim**, Graphe docks navigation cleanly into the 36px top bar (or fades a subtle bottom gradient scrim if a floating HUD is ever shown in Zen mode).

### State 2 — Book + Anchored Study Inspector (Click a Word or Verse)
- **Transition (<180ms ease-out):** Clicking any verse or English word smoothly slides the reading sheet left (55% width) and reveals the **Study Inspector** sheet on the right (45% width). The clicked verse stays vertically anchored with a subtle antique-brass underline (`#cfa96e`), and the selected word receives a soft rubric-crimson tint.
- **Center Gutter Rail (38px wide):** Borrowed from Numa Bible's strongest innovation and sharpened with hairline craft — nestled cleanly in the dark well between the two sheets:
  - Top: subtle drag-resize grip (`⋮⋮`)
  - Upper group: `U` underline + 5 restrained highlight dots (Brass, Sage, Slate, Crimson, Lavender)
  - Lower group: `Add Note`, `Copy Verse`, `Pin to Workbench`
  - *Why it works:* Tactile annotation controls stay immediately beside the text without ever popping a floating menu over the sentence you are reading.
- **Inspector Tabs (single crisp hairline strip):**
  1. `Greek / Hebrew` — Large serif lemma + Strong's & morphology pill, horizontal BSB translation-frequency bars, and a clean 3-column grid of verse interlinear word cards (lemma, transliteration, English gloss, morphology tag). Clicking any card updates the lexicon summary in place.
  2. `Cross-Refs` — TSK references rendered as readable mini-verse cards (hover to preview full context; click to jump or open parallel).
  3. `Parallel` — Stacked verse comparison across mounted packs (BSB, KJV, Greek/Hebrew).
  4. `Commentary` — Verse-synced commentary excerpts (JFB, Matthew Henry, Church Fathers) with clean source attribution.
  5. `Notes` — Instant personal markdown note anchored to `verse_id` in `user/notes.db`.

### State 3 — Disciplined Multi-Pane Workbench (`Ctrl+\` or Command Bar)
- **Max 3 Vertical Columns:** Tiled cleanly with 1px hairlines (e.g., `BSB (36%)` | `KJV or Greek (32%)` | `Notes / Commentary / Inspector (32%)`).
- **Link Set A by Default:** Scrolling or jumping in the primary pane keeps linked panes vertically synced by `verse_id`, indicated by a single subtle brass `● A` pill in the unified top bar.
- **Universal Command Palette (`Ctrl+K`):** Floating centered overlay with a soft **scrim** (`rgba(0,0,0,0.45)` dark / `rgba(28,24,20,0.22)` light), 1px hairline border, instant canonical reference parsing (`Rom 8:1`, `1 Cor 13:4-7`), live FTS5 search results with verse snippets, Strong's lookup, and workspace commands.

---

## 3. Color System — Warm Obsidian, Archival Linen & Rubrication

Every palette obeys two rules:
1. **No pure `#000000` or pure `#ffffff`:** Harsh binary black/white causes halation and eye fatigue during 60+ minute study sessions. Surfaces use warm ink-charcoal and museum linen undertones.
2. **Restrained Rubrication:** Historically, scribes and early Bible printers used deep red ink (**rubrication**) sparingly for chapter initials, section markers, and structural signposts. Graphe uses **oxblood crimson** for structural identity and *"written in Blood"* heritage, paired with **antique brass** for active study focus.

### Design Tokens

| Token | Warm Obsidian (Default Dark) | Archival Linen (Light) | Written in Blood (Easter Egg) | Role |
| :--- | :--- | :--- | :--- | :--- |
| `--bg-well` | `#0f0d0b` | `#ebe4d7` | `#0a0708` | Outer desk / gutter well behind sheets |
| `--bg-surface` | `#171411` | `#f7f3eb` | `#140d0f` | Primary reading & study sheet |
| `--bg-elevated` | `#201c18` | `#fdfbf6` | `#1e1316` | Word cards, command palette, hover fills |
| `--border-hairline` | `#2c2621` | `#ded6c7` | `#3b1c21` | 1px structural dividers & sheet outlines |
| `--border-strong` | `#3d352e` | `#c7bca9` | `#5c262d` | Focused inputs, active card outlines |
| `--text-primary` | `#ebe4d8` | `#1f1b17` | `#ebe0d4` | Scripture body prose (high comfort contrast) |
| `--text-secondary` | `#aba194` | `#5c544a` | `#b39b96` | Glosses, secondary metadata, tabs |
| `--text-muted` | `#756d63` | `#8c8377` | `#7a5e60` | Verse numbers, breadcrumbs, shortcut hints |
| `--accent-rubric` | `#c45147` | `#9e2d29` | `#c92c32` | Chapter drop-caps, active tab indicator, primary markers |
| `--accent-rubric-soft` | `rgba(196,81,71,0.16)` | `rgba(158,45,41,0.10)` | `rgba(201,44,50,0.22)` | Active word pill, command palette active row |
| `--accent-brass` | `#cfa96e` | `#a67a32` | `#cfa660` | Active verse underline, Link Set A badge, Greek highlights |
| `--accent-brass-soft` | `rgba(207,169,110,0.14)` | `rgba(166,122,50,0.12)` | `rgba(207,166,96,0.14)` | Verse focus wash, subtle callouts |

**Contrast Audit (Body Prose):**
- Warm Obsidian `#ebe4d8` on `#171411` ≈ **14.3:1** (far above WCAG AAA 7:1, yet softer than `#fff` on `#000`).
- Archival Linen `#1f1b17` on `#f7f3eb` ≈ **15.1:1** (crisp ink on warm rag paper).
- Written in Blood `#ebe0d4` on `#140d0f` ≈ **14.8:1** (dramatic mood with zero readability penalty).

---

## 4. Typography System (Print Craft on a GPU Renderer)

Blood's `pkg/ui` runs **HarfBuzz + FreeType** natively, meaning Graphe gets real kerning, ligatures, polytonic Greek diacritics, and RTL pointed Hebrew out of the box.

### Font Pairing (Open-Licensed / Bundled-Friendly)
- **Scripture Prose (Serif):** `Literata` or `Source Serif 4` (with `EB Garamond` option for Print / Written-in-Blood mode) — generous x-height, sturdy serifs at 16–22px, built specifically for long-form screen reading.
- **Original Languages:** `Gentium Plus` / `SBL Greek` (polytonic Greek) + `SBL Hebrew` / `Ezra SIL` (pointed RTL Hebrew with crisp niqqud placement).
- **UI Chrome (Sans):** `Inter` or `Instrument Sans` — clean optical geometry at 12–13px with tabular figures (`tnum`) for verse counts and frequency stats.
- **Linguistic Codes & Shortcuts (Mono):** `JetBrains Mono` / `IBM Plex Mono` at 11–12px for Strong's IDs (`G3056`), morphology codes (`N-NMS`), and keycap hints (`Ctrl+K`).

### Typographic Scale & Rhythm (4px Base Grid)
- **Book Title:** `32px` Serif, weight `500`, tracking `-0.02em`, centered or left-aligned cleanly above chapter 1.
- **Chapter Drop-Cap:** `52px` Serif, weight `500`, `--accent-rubric`, floats left spanning exactly 2 lines of body text with `10px` right padding.
- **Pericope Heading:** `11.5px` UI Sans (or Serif Small Caps), uppercase, tracking `+0.14em`, `--accent-brass` (or `--text-muted` in quiet mode), `28px` top margin / `10px` bottom margin.
- **Scripture Body:** `19px` default (user-scalable `15px–26px`), **leading** `1.68` (`~32px` line box), **measure** `60–64ch`, subtle paragraph spacing `14px`.
- **Verse Numbers:** `11px` UI Sans, superscript (`vertical-align: 0.35em`), `--text-muted`, `4px` trailing space — scannable when hunting a verse, invisible when reading continuously.
- **Poetry / Psalms Indentation:** Preserved hanging indents (`20px` / `36px`) for Hebrew parallelism rather than collapsing poetry into walls of prose.

---

## 5. Micro-Interactions & Keyboard Ergonomics

| Action | Shortcut | Interaction Feel |
| :--- | :--- | :--- |
| Command Palette (Jump / Search / Action) | `Ctrl+K` or `/` | Instant open (`100ms` scale `0.98 → 1`, opacity `0 → 1`), auto-selects current query |
| Toggle Study Inspector | `Ctrl+I` or click word/verse | Smooth `180ms` panel glide; active verse remains optically pinned |
| Toggle Multi-Pane Workbench | `Ctrl+\` | Adds/removes synced pane while keeping shared top chrome untouched |
| Next / Previous Chapter | `[` / `]` or `Alt+Left/Right` | Instant chapter swap + subtle top breadcrumb pulse |
| Focus Mode (Hide all secondary chrome) | `Ctrl+Shift+F` | Fades top bar to minimal opacity until hovered or summoned |
| Cycle Theme (Obsidian / Linen / Blood) | `Ctrl+Shift+T` | Crisp cross-fade across surfaces without layout shift |
| Close Inspector / Overlay | `Esc` | Predictable layered unwind (palette → inspector → focus) |

---

## 6. Extended Workflows (Picker, BYOR Library, Deep Word Study & App Icon)

### A. Instant Book & Chapter Picker (`Ctrl+G` or click top breadcrumb)
- **Zero clipping, zero nested dropdowns:** Opens as a centered hairline sheet over a soft **scrim**, split 65/35 between a canonical 66-book matrix (grouped cleanly by biblical genre: Law, History, Wisdom, Prophets, Gospels, Epistles, Apocalypse) and a crisp 5-column tabular chapter grid on the right.
- **Type-ahead immediately narrows:** Typing `1 cor` or `rom 8` filters the book matrix in real time; `Enter` opens immediately without touching the mouse.

### B. Offline BYOR Pack Library (Anti-Logos Catalog)
- **No store upsells, no opaque module trees:** One calm hairline-ruled table grouped by pack `kind` (`bible`, `alignment`, `lexicon`, `xref`, `commentary`), displaying `short_name` monospace badge, full title, upstream license pill (`CC0 Public Domain`, `CC BY 4.0`), local `.db` size, and mount toggle.
- **Transparent ownership:** Shows the exact local `./resources/` folder path and confirms `user/notes.db` stays isolated from resource packs, with one unobtrusive `+ Import Pack Folder` trigger.

### C. Deep Original-Language Word Study (In-Place Expansion)
- **Never hard-navigates away from Scripture:** Unlike web Bible apps that replace your chapter with a separate word page, clicking "Deep Word Study" widens the right inspector (42/58 split) while keeping the source verse anchored on the left.
- **Scannable hierarchy:** Large serif lemma (`λόγος` / `בְּרֵאשִׁית` RTL) + Strong's/morphology pill → concise gloss → horizontal BSB translation-frequency bars (click any bar to filter occurrences!) → concise lexicon tabs (`STEPBible`, `Abbott-Smith`, `Strong's`) → clickable verse occurrence list.

### D. Desktop App Icon Direction
- **Form language:** Architectural matte obsidian squircle with a crisp 1px edge highlight, built strictly from Graphe's 3-color palette (Warm Obsidian, Oxblood Rubric Crimson, Brushed Antique Brass) so it reads unmistakably at both `16px` taskbar scale and `128px` launcher scale — zero kitsch or literal blood splatters.

---

## 7. Seed Syllabus — Future "AAA UI Design" Course (Using Graphe)

Once `app-gui/` renders real screens, we can build an interactive course (`~/Projects/courses/ui-craft/`) where every module pairs a **broken/Logos-like "before"** screen with a **refined Graphe "after"** screen:

1. **Module 1 — Visual Hierarchy & De-Emphasis:** Killing toolbar soup; why muting chrome makes content feel twice as legible.
2. **Module 2 — Book Typography on Screens:** Measure (`58–66ch`), leading (`1.6–1.75`), optical alignment, drop-caps, and why verse numbers ruin rhythm if oversized.
3. **Module 3 — Color Beyond Dark Mode:** Tonal elevation, avoiding `#000`/`#fff` halation, APCA/WCAG contrast math, and using **rubrication** (one disciplined accent) instead of rainbow UI.
4. **Module 4 — Spatial Architecture & Progressive Disclosure:** Focus → Inspector → Workbench; anchored scroll and why floating popups break reading flow.
5. **Module 5 — Keyboard Craft & Micro-Interactions:** Designing `Ctrl+K` command palettes, <200ms transitions, and tactile **hover states** / focus rings.
6. **Module 6 — Translating Design Tokens to Native GPU Code:** Mapping typography, spacing grids, and state machines cleanly into Blood's `pkg/ui`.
