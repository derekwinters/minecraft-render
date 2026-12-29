"""Cloudreach: the Needlecrown variations with towers on the peaks, side by side.

    python -m blockrender scenes/cloudreach/needlecrown_peaks.py

The original Needlecrown concept (for reference, no peak towers) and the three
towered versions (Spiralspire, Forkcrown and Halo with a tower on each lesser
peak, USER: "try the needlecrown variations with towers on each mountain
peak"), each on the same, unchanged mountain, rendered from the same
front-left camera at one fixed scale (citykit.SHEET_SCALE) with the cloud
puffs at y 192 and no labels, aligned on the mountain's front corner so the
heights compare directly (citykit.compare_sheet).

Writes out/cloudreach_needlecrown_peaks.png
(tiles in out/_cloudreach_needlecrown_peaks/).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import citykit as K                                  # noqa: E402

# (folder/module, sheet name, one-line idea); heights come from each module
FAMILY = [
    ('needlecrown', 'Needlecrown (reference)', 'The original concept: a needle from the summit into a tiered crown '
                                               'city; no peak towers'),
    ('spiralspire_peaks', 'A. Spiralspire + towers', 'A twisted tower with its own spiral road on each lesser peak, '
                                                     'bridged level to a needle balcony'),
    ('forkcrown_peaks', 'B. Forkcrown + towers', 'A leaning prong tower with a small crown on each lesser peak, '
                                                 'bridged level to the nearest fork crown'),
    ('halo_peaks', 'C. Halo + towers', 'A slim tower on each lesser peak with a small halo at y 236, bridged to the '
                                       'main halo on a strut'),
]


def main():
    M, t = K.load_mountain()
    entries = []
    for name, label, idea in FAMILY:
        world, low = K.load_concept(name).city(M, t)
        entries.append((name, label, idea, world, low))
    K.compare_sheet(t, entries, 'out/cloudreach_needlecrown_peaks.png', 'out/_cloudreach_needlecrown_peaks',
                    'Cloudreach: the Needlecrown variations with towers on the mountain\'s peaks',
                    'Concept massing, every size an estimate; the mountain is unchanged (mountain/mountain.py). '
                    'Towers on the west shoulder (peak y 127), east subpeak (y 116) and north shoulder (y 101).')


if __name__ == '__main__':
    main()
