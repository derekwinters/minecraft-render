"""Cloudreach: the four cloud city concepts side by side.

    python -m blockrender scenes/cloudreach/compare.py

Each concept is built on the same, unchanged mountain and rendered from the
same front-left camera at one fixed scale (citykit.SHEET_SCALE), with the
cloud puffs at y 192 and no labels; the tiles are aligned on the mountain's
front corner so the heights compare directly (citykit.compare_sheet).

Writes out/cloudreach_concepts_compare.png (tiles in out/_cloudreach_compare/).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import citykit as K                                  # noqa: E402

# (folder/module, one-line idea); names and heights come from each module
CONCEPTS = [
    ('driftholm', 'Floating isles with rock undersides, joined by bridges; nothing touches the mountain'),
    ('highstilt', 'One walled deck city on six slender legs from the shoulders and ridges'),
    ('tetherfall', 'A floating citadel beside the peak, chained down; lift and stair from the summit'),
    ('needlecrown', 'The summit grows on as a stone needle into a tiered crown city'),
]


def main():
    M, t = K.load_mountain()
    entries = []
    for i, (name, idea) in enumerate(CONCEPTS):
        mod = K.load_concept(name)
        world, low = mod.city(M, t)
        entries.append((name, f'{i + 1}. {mod.NAME}', idea, world, low))
    K.compare_sheet(t, entries, 'out/cloudreach_concepts_compare.png', 'out/_cloudreach_compare',
                    'Cloudreach: four cloud city concepts on the same mountain',
                    'Concept massing, every size an estimate; the mountain is unchanged (mountain/mountain.py).')


if __name__ == '__main__':
    main()
