"""Cloudreach: Driftholm and its three variations side by side.

    python -m blockrender scenes/cloudreach/driftholm_variations.py

The original Driftholm concept and its variations (Skystair, Atollmere,
Rootholm), each on the same, unchanged mountain, rendered from the same
front-left camera at one fixed scale (citykit.SHEET_SCALE) with the cloud
puffs at y 192 and no labels, aligned on the mountain's front corner so the
heights compare directly (citykit.compare_sheet).

Writes out/cloudreach_driftholm_variations.png
(tiles in out/_cloudreach_driftholm_variations/).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import citykit as K                                  # noqa: E402

# (folder/module, one-line idea); names and heights come from each module
FAMILY = [
    ('driftholm', 'Original: floating isles with rock undersides, joined by bridges'),
    ('skystair', 'Eight isles climbing a narrowing spiral round the summit, a stair bridge each step'),
    ('atollmere', 'A citadel isle with moat and waterfalls inside a ring of small atoll isles'),
    ('rootholm', 'One great isle under a world tree, root strands below, four satellites hung on chains'),
]


def main():
    M, t = K.load_mountain()
    entries = []
    for i, (name, idea) in enumerate(FAMILY):
        mod = K.load_concept(name)
        world, low = mod.city(M, t)
        label = mod.NAME if i == 0 else f'{chr(64 + i)}. {mod.NAME}'
        entries.append((name, label, idea, world, low))
    K.compare_sheet(t, entries, 'out/cloudreach_driftholm_variations.png',
                    'out/_cloudreach_driftholm_variations',
                    'Cloudreach: Driftholm and three variations on the same mountain',
                    'Concept massing, every size an estimate; the mountain is unchanged (mountain/mountain.py).')


if __name__ == '__main__':
    main()
