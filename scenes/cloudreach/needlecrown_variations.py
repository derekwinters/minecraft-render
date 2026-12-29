"""Cloudreach: Needlecrown and its three variations side by side.

    python -m blockrender scenes/cloudreach/needlecrown_variations.py

The original Needlecrown concept and its variations (Spiralspire, Forkcrown,
Halo), each on the same, unchanged mountain, rendered from the same
front-left camera at one fixed scale (citykit.SHEET_SCALE) with the cloud
puffs at y 192 and no labels, aligned on the mountain's front corner so the
heights compare directly (citykit.compare_sheet).

Writes out/cloudreach_needlecrown_variations.png
(tiles in out/_cloudreach_needlecrown_variations/).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import citykit as K                                  # noqa: E402

# (folder/module, one-line idea); names and heights come from each module
FAMILY = [
    ('needlecrown', 'Original: the summit grows on as a stone needle into a tiered crown city'),
    ('spiralspire', 'A twisted needle with a road winding up it, balcony houses and a crown terrace'),
    ('forkcrown', 'The needle forks into three prongs, each holding a crown at its own height'),
    ('halo', 'A slim needle ringed by a floating halo city on spokes and struts, a second halo above'),
]


def main():
    M, t = K.load_mountain()
    entries = []
    for i, (name, idea) in enumerate(FAMILY):
        mod = K.load_concept(name)
        world, low = mod.city(M, t)
        label = mod.NAME if i == 0 else f'{chr(64 + i)}. {mod.NAME}'
        entries.append((name, label, idea, world, low))
    K.compare_sheet(t, entries, 'out/cloudreach_needlecrown_variations.png',
                    'out/_cloudreach_needlecrown_variations',
                    'Cloudreach: Needlecrown and three variations on the same mountain',
                    'Concept massing, every size an estimate; the mountain is unchanged (mountain/mountain.py).')


if __name__ == '__main__':
    main()
