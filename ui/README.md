# Smart-mirror UI sketches

Self-contained HTML mockups. Open any file in `sketches/` directly in a browser;
no server or internet connection needed.

| File | What it is |
| --- | --- |
| 001-refined-grid | Tile grid, dwell-to-open |
| 002-edges-and-reflection | Mirror kept clear, widgets on the edges |
| 003-radial-summon | Radial menu summoned by hand |
| 004-widget-kit | 12 widget looks |
| 005-wardrobe-module | Wardrobe / outfit check |
| 006-training-module | Training / workout timer |
| 007-training-wiki-map | Training wiki map (standalone, hand-written) |

## Editing

001-003, 005 and 006 are generated. Edit `sketches/_src/shared.css`, `shared.js`
or the per-layout `v*.txt`, then rebuild:

    python ui/sketches/_src/build.py

004 and 007 are hand-written HTML. Do not hand-edit the generated files.

## Fonts

Jost (variable, weight 100-400) is self-hosted in `sketches/fonts/` (latin,
latin-ext, cyrillic woff2) and declared in `fonts/jost.css` / `shared.css`.
Licence: SIL OFL 1.1 (`fonts/OFL.txt`). Keep the `fonts/` folder next to the
HTML files.

## Screenshots

`_src/shots.py` regenerates review screenshots into `_src/shots/`
(gitignored).
