"""Building-stone textures match the game's brightness.

Each texture in blockrender.textures.REFERENCE_MEANS must average to the
vanilla block's mean colour (see the table's source note), so renders are as
light as the game and the contrast between blocks (polished diorite against
stone bricks, for example) is right for design choices.

    python -m unittest tests.test_texture_brightness
"""
import os
import sys
import unittest

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from blockrender import textures as T  # noqa: E402

LUMA = np.array([0.299, 0.587, 0.114])

# texture generators measured against each reference, where the name differs
GENERATORS = {
    'deepslate': ['deepslate_side', 'deepslate_top'],
    'blackstone': ['blackstone', 'blackstone_top'],
    'smooth_stone': ['smooth_stone', 'smooth_stone_slab_side'],
}
# stone-and-moss textures keep their own hue; only their brightness is matched
BRIGHTNESS_ONLY = {'mossy_stone_bricks', 'mossy_cobblestone'}


def mean_rgb(tex):
    a = np.asarray(tex, np.float64)
    return a[..., :3][a[..., 3] > 0].mean(axis=0)


class TextureBrightnessTest(unittest.TestCase):
    def test_means_match_reference(self):
        for name, ref in T.REFERENCE_MEANS.items():
            ref = np.array(ref, np.float64)
            for gen in GENERATORS.get(name, [name]):
                with self.subTest(texture=gen):
                    m = mean_rgb(getattr(T, gen)())
                    self.assertAlmostEqual(m @ LUMA, ref @ LUMA, delta=max(2.5, 0.03 * (ref @ LUMA)),
                                           msg=f'{gen} brightness {m.round(1)} vs game {ref}')
                    if name not in BRIGHTNESS_ONLY:
                        self.assertLess(np.abs(m - ref).max(), 4.0,
                                        f'{gen} colour {m.round(1)} vs game {ref}')

    def test_diorite_against_stone_bricks(self):
        ratio = mean_rgb(T.polished_diorite()) @ LUMA / (mean_rgb(T.stone_bricks()) @ LUMA)
        self.assertAlmostEqual(ratio, 195 / 122, delta=0.05)

    def test_stone_bricks_keep_their_bevels(self):
        """Bright top/left bevels make stone bricks read light in the game:
        the brightest 5% of pixels sit about 1.22x the mean (not a flat face)."""
        lum = np.asarray(T.stone_bricks(), np.float64)[..., :3] @ LUMA
        p5, p95 = np.percentile(lum, [5, 95]) / lum.mean()
        self.assertGreater(p95, 1.15)
        self.assertLess(p95, 1.30)
        self.assertGreater(p5, 0.70)


if __name__ == '__main__':
    unittest.main()
