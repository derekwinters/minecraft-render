"""Cloudreach: the original Needlecrown beside Needlecrown Grand.

    python -m blockrender scenes/cloudreach/needlecrown_grand_compare.py

Both on the same, unchanged mountain, rendered from the same front-left
camera at one fixed scale (citykit.SHEET_SCALE) with the cloud puffs at
y 192 and no labels, aligned on the mountain's front corner so the sizes
and heights compare directly (citykit.compare_sheet). USER: "I wanted to see
a bigger needlecrown with multiple towers."

Writes out/cloudreach_needlecrown_grand_compare.png
(tiles in out/_cloudreach_needlecrown_grand_compare/).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import citykit as K                                  # noqa: E402

PAIR = [
    ('needlecrown', 'Needlecrown (original)', 'A needle from the summit into three tiers, lowest ring 65 across'),
    ('needlecrown_grand', 'Needlecrown Grand', 'A wider needle into five tiers, lowest ring 101 across, and a crowned '
                                               'needle on each lesser peak, two joined to the city as districts'),
]


def main():
    M, t = K.load_mountain()
    entries = []
    for name, label, idea in PAIR:
        world, low = K.load_concept(name).city(M, t)
        entries.append((name, label, idea, world, low))
    K.compare_sheet(t, entries, 'out/cloudreach_needlecrown_grand_compare.png',
                    'out/_cloudreach_needlecrown_grand_compare',
                    'Cloudreach: Needlecrown and Needlecrown Grand',
                    'Concept massing, every size an estimate; the mountain is unchanged (mountain/mountain.py).')


if __name__ == '__main__':
    main()
