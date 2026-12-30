"""Cloudreach, Needlecrown Grand buildings: the four detailed buildings side by side.

    python -m blockrender scenes/cloudreach/needlecrown_buildings/overview.py

The terrace house, garden chapel, turret and market shop, each from the
front-left at the same camera and scale, standing on their terrace floor.
Writes out/cloudreach_needlecrown_buildings.png (tiles in
out/_cloudreach_needlecrown_buildings/).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import nbkit as N                       # noqa: E402
import terrace_house                    # noqa: E402
import garden_chapel                    # noqa: E402
import turret                           # noqa: E402
import market_shop                      # noqa: E402

OUT = 'out/cloudreach_needlecrown_buildings.png'
TILES = 'out/_cloudreach_needlecrown_buildings'


def main():
    entries = [
        ('terrace_house', 'Terrace house', 'Lowest ring. 7 x 9, two storeys, purple gable to the street, '
         'chimney with a campfire.', terrace_house.build()[0]),
        ('market_shop', 'Market shop', 'Market tier. 7 x 6, open counter under an awning, jettied '
         'living room above.', market_shop.build()[0]),
        ('garden_chapel', 'Garden chapel', 'Cherry garden tier. 7 x 11, steep roof, lancets, '
         'rose window, bell-cote.', garden_chapel.build()[0]),
        ('turret', 'Turret', 'Turret ring. 7 across, corbelled chamber 9 across, amethyst cone, '
         'spiral stair inside.', turret.build()[0]),
    ]
    N.sheet(entries, OUT, TILES, 'Cloudreach, Needlecrown Grand: four detailed buildings',
            'Stone: polished andesite walls, stone brick trim, chiseled bands, smooth stone paving. '
            'Roofs: purple concrete stairs, amethyst ridges and cones, gold finials. '
            'Glass: purple stained glass. Wood: spruce.')


if __name__ == '__main__':
    main()
