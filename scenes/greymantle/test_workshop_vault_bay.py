"""The workshop vault study's golem bay (workshop_vault_kit U_HOLDING): a vault
starts 2 high (the third row is a later expansion), so the 10 double chests the
golem walks to first, in those two rows, hold each variant's main goods, the
furnace bank's output first, each labelled.

    python -m unittest discover -s scenes/greymantle -p 'test_workshop_vault_bay.py'
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import workshop_vault_kit as V                          # noqa: E402
from blockrender.mason.copper_column import later_row   # noqa: E402

FIRST = {'stone': ['Stone (furn.)', 'Cobblestone', 'Smooth Stone'],     # the bank's output first
         'ore': ['Iron (furn.)', 'Raw Ore', 'Gold (furn.)'],
         'portal': ['Nether Bricks', 'Basalt', 'Netherrack']}


class WorkshopVaultBay(unittest.TestCase):
    def test_every_variant(self):
        for key in ('stone', 'ore', 'portal'):
            with self.subTest(key):
                w, info = V.build(key, 'U', V.U_G)
                R = info['vault']
                slots = {(tuple(c), s['level']): s for s in R['slot_list'] for c in s['cells']}
                bay = [slots[((x, z), y)] for x, y, z in R['copper_column']['bay']]
                self.assertEqual(len(bay), 10)
                golems = R['copper_column']['golems']            # a busy vault: 2 golems, one chest
                self.assertEqual(len(golems), 2)
                self.assertEqual(R['golems'], 2)
                self.assertTrue(all(w.get(*p).name == 'copper_golem' for p in golems))
                self.assertEqual([s['short'] for s in bay[:3]], FIRST[key])
                for s in bay:                                   # labelled, in its frame, not a third row
                    self.assertTrue(s.get('icon'), s['code'])
                    self.assertEqual(s['sort'], 'golem')
                    fx, fz = s['frame_at']
                    self.assertEqual(w.get(fx, s['frame_y'], fz).get('item'), s['icon'])
                    self.assertFalse(s['ring'] == 'outer' and s['level'] == V.GH.CELLAR + 1, s['code'])
                for p in R['copper_column']['bay']:
                    self.assertFalse(later_row(w, p), p)
                later = [s for s in R['slot_list'] if s.get('sort') == 'later']   # sorted slowly
                self.assertEqual(len(later), len(R['slot_list']) - 10)


if __name__ == '__main__':
    unittest.main()
