# Modular Castle

A castle built from **16 x 16 plot modules** in the *greymantle* style: grey
stone-brick walls weathered with cracked and mossy bricks, a cobblestone base,
polished diorite and deepslate-brick accents and deepslate-tile roofs.

## Ward 1

The first ward is a **4 x 4 grid of plots (64 x 64)** inside a 4-thick curtain
that stands centred on the plot seams, with an 8 x 8 corner tower at each
corner, a seam tower in the middle of the left, right and back sides and a
twin-tower gatehouse on the gate plot. Every plot has a 2-block border, so
two neighbouring plots leave a 4-wide gravel lane between them and every
building stands on its plot's 12 x 12 usable area (or on whole plots).

The layout is settled (`wards/v10_ward.json`, Dec 2026). Plot (i, j) counts
from the front-left: i runs west to east, j from the gate (north) to the back.

| | West (i 0) | i 1 | i 2 | East (i 3) |
|---|---|---|---|---|
| **Back (j 3)** | Animal pens | Food farm | Food farm | Food farm |
| **j 2** | Animal pens | Kitchen house | Tall tower house | Lava house |
| **j 1** | Animal pens | Enchanting bell tower | Stonemason | Fountain |
| **Front (j 0)** | Stable and paddock | Stable and paddock | Gate court + gatehouse | Armory and smithy |

## Standalone plot modules

The logging hut and the farmhouse cottage are plot modules in the same style
that are not placed in ward 1; their 3D files are in the module's own frame.

## How it is built

- Styles, building specs and ward files drive the layered tooling in
  `castlekit/` (see `styles/README.md`); a few modules have their own builder
  scripts (`food_farm.py`, `farmhouse_ranch/cottage_kit.py`).
- `ward_scene.py` renders the whole ward; each module page lists the scene
  that renders it and offers its Litematica, structure-block and viewer files.
- Background and history: `catalog.md` (grid, storey standard, materials and
  earlier layouts), `GOLEM_VARIANTS.md` (the storage vaults).
