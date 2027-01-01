"""The Mason words the standard chunk vault took (switch-over batch 20):
the `vault plot:` kind, the `chunk vault:` line's cores, slots, golems,
own core and copper chests, the `stamp:` line, and the sidecar's
`keep`, `without`, `guides`, `marks`, `tint` and grid sheets.

    python -m pytest -q tests/test_mason_vault_plot.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from blockrender.mason import compile_file              # noqa: E402
from blockrender.mason import chunk_vault as CV         # noqa: E402
from blockrender.mason.load import settings             # noqa: E402
from blockrender.mason.reading import MasonError        # noqa: E402

PLOT = """theme: greymantle
site: {site}

buildings:
  - name: house
    vault plot: {plot}
    chunk vault:
{vaults}
"""
VAULT = """      - corner: {{x: {x}, z: 0}}
        turned: mirror x
{more}"""


def build(more='        core: corner\n        slots: 1 3 5 13\n', plot='bare', site='1x1 chunks', n=1, extra='',
          sidecar=None):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'v.mason.yaml')
        with open(path, 'w') as f:
            f.write(PLOT.format(site=site, plot=plot, vaults=''.join(VAULT.format(x=16 * i, more=more)
                                                                     for i in range(n))) + extra)
        if sidecar:
            with open(os.path.join(d, 'v.mason.toml'), 'w') as f:
                f.write(sidecar)
            return compile_file(path), settings(path)
        return compile_file(path)


class VaultPlot(unittest.TestCase):
    def test_the_corner_core_is_the_library_vault(self):
        b = build()
        w, _ = CV.placed('mirror x', (0, 0), (1, 3, 5, 13))
        self.assertEqual({p: (k.name, k.props) for p, k in b.world.blocks.items() if p[1] < -1},
                         {p: (k.name, k.props) for p, k in w.blocks.items() if p[1] < -1})
        self.assertEqual(b.vault_plot['vaults'][0]['double'], 30)

    def test_a_copper_column_is_the_library_vault_with_one_copper_chest(self):
        b = build('        core: corner\n        copper column: C1 cell 2\n')
        w, m = CV.placed('mirror x', (0, 0), coppers=(CV.Copper(column=('C', 1, 2)),))
        self.assertEqual(list(b.vault_plot['vaults'][0]['coppers']), ['C1'])
        self.assertEqual(list(m['coppers']), ['C1'])
        self.assertEqual({p: (k.name, k.props) for p, k in b.world.blocks.items() if p[1] < -1},
                         {p: (k.name, k.props) for p, k in w.blocks.items() if p[1] < -1})
        self.assertEqual(sum(k.name == 'copper_chest' for k in b.world.blocks.values()), 2)
        self.assertEqual(b.vault_plot['vaults'][0]['double'], 29)

    def test_no_copper_column_named_builds_none(self):
        b = build('        core: corner\n')
        self.assertEqual(b.vault_plot['vaults'][0]['coppers'], {})
        self.assertFalse(any(k.name in ('copper_chest', 'hopper') for k in b.world.blocks.values()))

    def test_a_copper_column_the_vault_lacks_is_refused(self):
        with self.assertRaisesRegex(MasonError, 'bay C has columns 1 to 2'):
            build('        core: corner\n        copper column: C3\n')
        with self.assertRaisesRegex(MasonError, 'one copper column'):
            build('        core: corner\n        copper column: C1\n        coppers: [column A2]\n')

    def test_every_core(self):
        counts = {'corner': 30, 'out 1': 30, 'in 2': 36, 'in 4': 33, 'middle': 33, 'deep straight': 33, 'deep u': 33}
        for core, n in counts.items():
            with self.subTest(core=core):
                b = build(f'        core: {core}\n        slots: none\n')
                self.assertEqual(b.vault_plot['vaults'][0]['double'], n)
                self.assertEqual(b.vault_plot['vaults'][0]['coppers'], {})

    def test_an_unknown_core(self):
        with self.assertRaises(MasonError) as e:
            build('        core: sideways\n')
        self.assertIn('core', str(e.exception))

    def test_golems_only_where_said(self):
        b = build('        core: corner\n        slots: 1 3\n        golems: 3\n')
        golems = [p for p, k in b.world.blocks.items() if k.name == 'copper_golem']
        self.assertEqual(len(golems), 1)

    def test_stone_fill_and_several_vaults(self):
        b = build(plot='stone fill from row -9 to -11', site='2x1 chunks', n=2)
        self.assertEqual(len(b.vault_plot['vaults']), 2)
        self.assertEqual(b.world.get(3, -11, 3).name, 'stone')
        self.assertEqual(b.world.get(19, -11, 3).name, 'stone')

    def test_a_copper_with_its_feed_line(self):
        more = ('        core: corner\n        slots: none\n        coppers:\n'
                '          - 3\n'
                '          - 1 line 9 -1 6 then 3 -1 6 then 3 -1 2 then 2 -1 2 barrel at 9 0 6\n')
        m = build(more).vault_plot['vaults'][0]
        self.assertEqual(sorted(m['coppers']), [1, 3])
        self.assertEqual(len(m['coppers'][3]['column']), 6)
        self.assertGreater(len(m['coppers'][1]['column']), 6)


class Stamp(unittest.TestCase):
    def test_a_file_stamped_over_the_vault(self):
        cottage = os.path.join(ROOT, 'scenes', 'greymantle', 'farmhouse_ranch', 'cottage_white_pale_oak.variant.toml')
        extra = f"    stamp:\n      file: {cottage}\n      at: 0 0 0\n      mirrored: yes\n      rows from: 0\n"
        b = build(extra=extra)
        self.assertTrue(any(k.name.startswith('pale_oak') for p, k in b.world.blocks.items() if p[1] >= 0))
        self.assertFalse(any(p[1] < 0 and k.name.startswith('pale_oak') for p, k in b.world.blocks.items()))


class Sidecar(unittest.TestCase):
    def test_the_new_cut_and_sheet_keys(self):
        side = """name = "v"
[cuts.plan]
camera = "ortho top"
clip = {y = ["", -6]}
keep = [{x = [0, 3], y = [-7, -2], z = [0, 3]}]
without = ["lantern"]
guides = [{box = {x = [4, 5], z = [4, 5]}, y = -5, colour = [200, 60, 40]}]
marks = [{at = [6.5, -6, 2.5], text = "5", colour = [40, 90, 200]}]
tint = [{x = [6, 6], y = [-7, -5], z = [12, 12]}]
note = "A note."
[sheets.both]
views = ["plan", "plan"]
columns = 2
notes = ["one", "two"]
subtitle = "Under the title."
footer = ["A rule.", "   its second line"]
"""
        _, s = build(sidecar=side)
        cut = s.cuts['plan']
        self.assertEqual(cut['without'], ['lantern'])
        self.assertEqual(cut['marks'][0]['text'], '5')
        self.assertEqual(s.sheets['both']['columns'], 2)

    def test_a_misspelt_cut_key(self):
        with self.assertRaises(Exception):
            build(sidecar='[cuts.plan]\ncamera = "ortho top"\nguide = []\n')


if __name__ == '__main__':
    unittest.main()
