# Graphe Backlog

- [x] Faster scrolling on laptop touchpad (increase touchpad/wheel scroll multiplier + PageUp/PageDown / Shift+wheel fast scroll).
- [x] Clamp reader scroll bounds so you cannot scroll past the top of chapter 1 (above verse 1 into blank space) or past the bottom of the chapter.
- [x] Workbench Pane 2 translation dropdown: open an anchored dropdown right under Pane 2's own chevron/header (selecting Pane 2 directly) instead of opening the top-bar primary translation popover.
- [x] Workbench Pane 2 individual clickable words: wire inline word tokenization/Strong's alignment for Pane 2 verses so clicking an individual word in Pane 2 selects its matching Strong's lemma just like Pane 1.
- [x] Fix WLC (Westminster Leningrad Codex / Hebrew) glyph issues in Parallel tab (missing/broken Hebrew cantillation/nikkud or font fallback glyphs).
- [x] Audit and fix gutter/bookmark icon functionality: visible bookmark ribbon & note badge on bookmarked/noted verses in ALL layouts (not just wide Focus), bookmark the actually selected or top-visible verse on scroll (not always v1), and verify Copy/Highlight/Note/Bookmark/Workbench icons all work cleanly with clear feedback.
- [x] Allow scrolling past the bottom/top of a chapter (plus Down on last verse / Up on verse 1) to advance to the next/previous chapter without clicking.
- [x] Center the top chrome bar search trigger horizontally across the true window center (fix left-shift in Focus mode where right controls are wider than left controls).
- [x] Customizable Link Set system: make the top-bar `● A` pill (and pane link badges) interactive to configure Link Sets (`A` / `Off`) independently per pane (Primary Reader, Pane 2 Parallel, Study Inspector) + allow linking Inspector so scrolling the chapter live-updates the Inspector's Interlinear/Refs/Parallel/Commentary to the verse currently in view.
- [x] Easily accessible documentation for both humans and AI agents to build and import their own BYOR resource packs (all 5 pack kinds + verification) — see `docs/IMPORT_RESOURCES.md` and `AGENTS.md`.
- [x] Continuous multi-chapter scrolling (seamless chapter-to-chapter & book-to-book sliding stream instead of per-chapter segmentation).
- [x] Remove remaining gold/brass pill bubbles in the Study Inspector (replace filled/bordered brass badges with quiet tonal or typographic treatments).
- [x] Version control & remotes: ensure clean git repo, commit verified work, and mirror to both Gitea (`occupyjoshua/graphe` on `http://home-server:3002`) and a private GitHub repo (`graphe`, public later).
