"""The captions Mason's pictures give their parts (blockrender/mason/captions.py),
and a line's own `label "..."` (words.take_label, the YAML form's `label:` key)."""
import os
import re
import unittest

from blockrender.render import L, iso
from blockrender.mason import captions as C
from blockrender.mason.cli import settings
from blockrender.mason.compiler import compile_text
from blockrender.mason.load import load
from blockrender.mason.pictures import plan
from blockrender.mason.to_mason import to_mason
from blockrender.mason.words import take_label
from blockrender.mason.yaml_form import to_yaml

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GREY = os.path.join(REPO, 'scenes', 'greymantle')
HOUSE = '''site: 1x1 chunks
at: 6 from left, 6 from front
box: 7 wide, 7 deep, 5 tall, label "Tower: 7 x 7, three storeys"
door: front, polished diorite jambs, label "Guard room door: dark oak, diorite jambs"
roof: hip
things: well, 1 from left, 1 from front, label "Well"
'''
SWITCHED = (('watch_tower', 'watch-tower'), ('apiary', 'apiary'), ('timber_bridge', 'bridges/timber'),
            ('kitchen_house', 'kitchen_house'), ('stable', 'stable'), ('food_farm', '.'), ('cottage', 'farmhouse_ranch'))


class Label(unittest.TestCase):
    def test_a_line_gives_its_caption(self):
        self.assertEqual(take_label('front, label "Guard room door", polished diorite jambs'),
                         ('front, polished diorite jambs', 'Guard room door'))
        self.assertEqual(take_label('front'), ('front', ''))
        b = compile_text(HOUSE)
        self.assertEqual(b.captions['box'], 'Tower: 7 x 7, three storeys')   # its capitals kept
        self.assertEqual(b.said['door'], 'front, polished diorite jambs')   # not part of what it says

    def test_the_yaml_form_says_it_as_a_label_key(self):
        text = to_yaml(HOUSE, 'house.mason')
        self.assertIn('label: "Guard room door: dark oak, diorite jambs"', text)
        self.assertIn('{thing: well, left: 1, front: 1, label: "Well"}', text)
        back = to_mason(text, 'house.mason.yaml')
        self.assertIn('door: front, polished diorite jambs, label "Guard room door: dark oak, diorite jambs"', back)
        self.assertEqual(compile_text(back).captions, compile_text(HOUSE).captions)


class Caption(unittest.TestCase):
    def setUp(self):
        self.b = compile_text('site: 1x1 chunks\nat: 6 from left, 6 from front\nbox: 7 wide, 7 deep, 5 tall\n'
                              'door: front\nroof: hip\n'
                              'walls: stone bricks, cobblestone 3 high at the foot\n'
                              'things: well, 1 from left, 1 from front, water 3 deep\n')

    def cap(self, word, *texts):
        return C.caption(self.b, word, list(texts))

    def test_a_line_reads_as_a_caption(self):
        self.assertEqual(self.cap('site', 'site: 1x1 chunks  (16 x 16 blocks)'), 'Site: 16 x 16 blocks')
        self.assertEqual(self.cap('box', 'box: 7 wide, 7 deep, 5 tall'), 'Building: 7 x 7, 5 tall')
        self.assertEqual(self.cap('door', 'door: front', '2 high; theme: dark oak'), 'Door: dark oak')
        self.assertEqual(self.cap('things', 'things: well, 2 from left, 2 from front, water 3 deep'),
                         'Well: water 3 deep')

    def test_a_long_line_is_one_caption_cut_at_a_phrase(self):
        got = self.cap('walls', 'walls: stone bricks, cobblestone 3 high at the foot,',
                       'deepslate brick band 1 high at the top of every floor between storeys', 'Theme: weathered')
        self.assertLessEqual(len(got), C.LONGEST)
        self.assertEqual(got, 'Walls: weathered, stone bricks')

    def test_a_label_worked_out_loses_its_coordinates(self):
        self.assertEqual(self.cap('', 'Open all round: posts to y = 2, the roof on them'),
                         'Open all round: posts, the roof on them')
        self.assertEqual(self.cap('', 'Gate: spruce fence gate, 1 wide, x = 7'), 'Gate: spruce fence gate, 1 wide')
        self.assertIsNone(self.cap('paths', 'Path 1: starting at 5 from left and 5 from front,',
                                   'then 7 to the right'))

    def test_points_on_one_spot_merge(self):
        cam = iso('front-left')
        pairs = [('a', L('Door: dark oak', (1, 1, 1))), ('b', L('Lantern', (1.05, 1, 1))),
                 ('c', L('Roof: hip', (5, 5, 5)))]
        self.assertEqual([lb.text for _, lb in C.near(pairs, cam)], ['Door: dark oak; lantern', 'Roof: hip'])


class Switched(unittest.TestCase):
    def test_the_switched_buildings_read_as_captions(self):
        for name, folder in SWITCHED:
            path = os.path.join(GREY, folder, name + '.mason.yaml')
            b = load(path)
            for v in plan(b, settings(path)):
                if v.make:
                    continue
                for lb in v.labels:
                    self.assertNotRegex(lb.text, r'\b[xyz] = |theme: |\(\d', (name, v.name))
                    self.assertFalse(lb.text.endswith(','), (name, v.name, lb.text))
                spots = [lb.at for lb in v.labels]
                self.assertEqual(len(spots), len(set(spots)), (name, v.name))   # never a label in pieces

    def test_the_watch_tower_names_its_parts(self):
        path = os.path.join(GREY, 'watch-tower', 'watch_tower.mason.yaml')
        views = {v.name: v for v in plan(load(path), settings(path))}
        iso_texts = {lb.text for lb in views['iso'].labels}
        for want in ('Tower: 7 x 7, three storeys', 'Guard room door: dark oak, diorite jambs',
                     'Lookout roof: hip, deepslate tiles, spruce finial', 'Site: 16 x 16 blocks'):
            self.assertIn(want, iso_texts)
        self.assertFalse(any(re.search(r'\d+ wide, \d+ deep', t) for t in iso_texts))


if __name__ == '__main__':
    unittest.main()
