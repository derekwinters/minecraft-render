"""A ward stamping a Mason building onto its plots (castlekit/ward.py, the
placement key "mason"; blockrender/mason/stamp.py).

    python -m unittest discover -s scenes/greymantle -p 'test_ward_mason.py'
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from castlekit import Ward                               # noqa: E402

COTTAGE = '../examples/mason/step136_cottage.mason.yaml'   # from scenes/greymantle
PLOT = 'open_cr1'                                          # an open plot of ward 1, (2, 1)


def ward_with(**placement):
    """Ward 1 with its open plot holding a Mason building."""
    wd = Ward('v10_ward')
    pl = dict(dict(id=PLOT, plots=[[2, 1]], mason=COTTAGE), **placement)
    wd.placements[PLOT] = pl
    for i, p in enumerate(wd.data['buildings']):
        if p['id'] == PLOT:
            wd.data['buildings'][i] = pl
    return wd


class MasonOnAPlot(unittest.TestCase):
    def test_the_building_stands_on_its_plot_at_the_walking_level(self):
        wd = ward_with()
        w, own, infos, blds = wd.build(ids=[PLOT], pads=True)
        self.assertEqual(blds[PLOT].kind, 'mason')
        x0, x1, z0, z1 = wd.usable_box(PLOT)
        mine = own[PLOT]
        self.assertTrue(mine)
        low = [p for p in mine if p[1] < wd.g + wd.overhead]
        self.assertTrue(all(x0 <= x <= x1 and z0 <= z <= z1 for x, _, z in low))   # nothing low in the lanes
        doors = [p for p in mine if w.get(*p).name.endswith('_door')]
        self.assertEqual(min(y for _, y, _ in doors), wd.g)              # its door on the walking level
        self.assertEqual(infos[PLOT]['footprint'], wd.module_box(PLOT))

    def test_a_turned_building_faces_another_way(self):
        def facing(wd):
            w, own, _, _ = wd.build(ids=[PLOT])
            return {w.get(*p).props['facing'] for p in own[PLOT] if w.get(*p).name.endswith('_door')}
        self.assertNotEqual(facing(ward_with()), facing(ward_with(turn=1)))

    def test_swaps_on_the_placement(self):
        w, own, _, _ = ward_with(swap={'oak planks': 'birch planks'}).build(ids=[PLOT])
        names = {w.get(*p).name for p in own[PLOT]}
        self.assertNotIn('oak_planks', names)

    def test_a_missing_file_is_named(self):
        with self.assertRaisesRegex(FileNotFoundError, 'nothing.mason.yaml'):
            ward_with(mason='nothing.mason.yaml').building(PLOT)


if __name__ == '__main__':
    unittest.main()
