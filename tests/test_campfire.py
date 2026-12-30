"""The campfire always burns: drawn with its fire, exported lit, and drawn
with its fire in the 3D viewer.

    python -m unittest tests.test_campfire
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from blockrender import World, iso                                    # noqa: E402
from blockrender.export import Model, _viewer_data, state_planes     # noqa: E402
from blockrender.shapes import block_quads                            # noqa: E402
from blockrender.states import Mapper                                 # noqa: E402


def fire_quads(w, pos):
    from blockrender.palette import material
    fire = material(w.get(*pos).name).texture('fire')
    return [q for q in block_quads(w, pos, w.get(*pos), iso()) if q.tex is fire]


class CampfireTest(unittest.TestCase):
    def test_always_burns(self):
        for name in ('campfire', 'soul_campfire'):
            for lit in (True, False, None):
                with self.subTest(name=name, lit=lit):
                    w = World()
                    w.put(0, 0, 0, name, **({} if lit is None else {'lit': lit}))
                    self.assertEqual(len(fire_quads(w, (0, 0, 0))), 2)       # two crossed planes
                    mid, props = Mapper(w).state((0, 0, 0))
                    self.assertEqual(mid, 'minecraft:' + name)
                    self.assertEqual(props['lit'], 'true')

    def test_viewer_draws_the_fire(self):
        w = World()
        w.put(0, 0, 0, 'campfire', facing='+x')
        data = _viewer_data(Model(w, name='t'), 't', '')
        (e,) = [e for e in data['palette'] if e['id'] == 'minecraft:campfire']
        self.assertEqual(len(e['boxes']), 5)                          # four logs, the ember log
        self.assertEqual(len(e['planes']), 2)
        self.assertTrue(all(len(p) == 7 for p in e['planes']))        # each with its fire tile
        self.assertEqual(state_planes('minecraft:stone', ()), [])


if __name__ == '__main__':
    unittest.main()
