"""Greymantle path: ten design proposals in the stone arch bridge's style.

The user (Dec 2026): "For the sake of the path design, consider the in progress 5 wide
bridge final. Come up with 10 design proposals that match the style for a path."

Every proposal keeps the standing path spec (USER): 5 wide = a 3-wide walk + a 1-block
outer edge row each side, all flush (no curb, no raised kerb), no fence or wall railing,
light posts on the edge rows (the bridge's lantern post: stone brick, two stone-brick
walls, lantern at walking level + 3). They differ in the edge rows' and the walk's
blocks, the post arrangement and the side of the path where the ground falls away. All
ten are proposals (ESTIMATE); every block is one the bridge already uses. No bridge is
drawn: its width was still being settled (PR 114), so the path stands on its own.

The user picked proposal 10, the chevron walk: "The closest to my vision is the chevron one.
I don't want straight lines of blocks like the others. I'll probably be more random with
the interior texturing than Chevron though." The path's finished stage (path_kit.py,
path.py) is now a randomised chevron; these ten stay as the record of the choice.

Each proposal is a function on the same test piece (proposals_kit.py): a straight run
over world x -3..25 (0-lines x 0, 10, 20; 5-lines x 5, 15, 25), a 90-degree bend and a
short run south over its 5- and 0-lines z 5 and 10, on grass falling 2 blocks away in
front. It lays the blocks and returns its labels.

Renders (out/):
  path_proposal_NN_<key>.png      one labelled iso per proposal (NN 01..10)
  path_proposals_sheet.png        all ten, 2 columns x 5 rows, for a phone
  path_proposals_plan_sheet.png   all ten from above, the same grid
Sheet tiles go to out/_path_proposals/ (scratch, not renders).

    python -m blockrender scenes/greymantle/path/proposals.py
"""
import os
import sys
import textwrap
from dataclasses import dataclass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import proposals_kit as PK                               # noqa: E402
from proposals_kit import (BRICK, KERB, PAVE, COBBLE, COBBLE_STAIRS,   # noqa: E402
                           TRIM_STAIRS, CHISELED, DIORITE, DEEPSLATE, MOSSY_MIX)
from PIL import Image, ImageDraw                          # noqa: E402
from blockrender import render, iso, ortho, L, Style      # noqa: E402
from blockrender.render import font                       # noqa: E402

OUT = 'out'
TILES = 'out/_path_proposals'

# ------------------------------------------------------------------ view
LABEL_SIZE = 40        # view only: label font px on the single renders
ISO = dict(yaw=20, pitch=30)   # view only: front-left, turned well toward the front face
SINGLE_LONG = 3400     # view only: long side of each single render (>= 1600, CLAUDE.md)
TILE_W = 1100          # view only: sheet tile width px (2 across: ~2300 px sheet)
SHEET_COLS = 2         # USER (brief): 2 columns x 5 rows, for a phone
HEAD_NUM = 96          # view only: tile number font px (legible at phone width, ~0.5x)
HEAD_NAME = 62         # view only: tile name font px
HEAD_IDEA = 38         # view only: tile idea font px
SHEET_TITLE = 64       # view only: sheet title font px
GAP = 28               # view only: px between tiles
BG = (236, 233, 226)


def st():
    return Style(label_size=LABEL_SIZE, label_gap=12)


@dataclass
class Proposal:
    num: int
    key: str
    name: str
    idea: str
    blocks: str
    lay: object        # function(piece) -> [labels]

    @property
    def file(self):
        return f'path_proposal_{self.num:02d}_{self.key}'


PROPOSALS = []


def proposal(num, key, name, idea, blocks):
    def deco(fn):
        PROPOSALS.append(Proposal(num, key, name, idea, blocks, fn))
        return fn
    return deco


# Label anchors on the test piece (run along z = 0: front edge z -2, back edge z 2).
FRONT, BACK = -2, 2


def _common(p):
    """Labels every proposal shares: the 5 rows and the bend."""
    return [
        L('Bend: edge rows turn the corner, walk stays open', p.top((28, 1)), 'right'),
    ]


# ================================================================== the ten
@proposal(1, 'bridge_rhythm', 'Bridge rhythm',
          "The bridge deck on the ground, with the bridge's whole post rhythm: lantern pairs on the 0s, one-brick posts on the 5s.",
          'Edge: weathered stone bricks. Walk: polished andesite kerbs, stone-brick centre. '
          'Posts: lantern pairs on every 0, block posts on every 5, both edge rows.')
def p01(p):
    p.pave(edge=BRICK)
    p.lantern_pairs()
    for c in p.edges_on(PK.POST_EVERY, PK.MARK_EVERY):
        p.marker(c)
    return [
        L('Lantern pair on the 0-line (x 10)', p.post_top((10, FRONT)), 'left'),
        L('Block post: one stone brick on the 5-line (x 15)', p.mark_top((15, FRONT)), 'left'),
        L('Edge row: weathered stone bricks, flush', p.top((3, FRONT)), 'left'),
        L('Walk: andesite kerbs, stone-brick centre (3 wide)', p.top((2, 0)), 'left'),
        L('Block post on the 5-line past the bend (z 5)', p.mark_top((26, 5)), 'right'),
        L('Lantern post on the bend\'s outer corner', p.post_top(p.outer_corner()), 'right'),
    ] + _common(p)


@proposal(2, 'dark_border', 'Dark border',
          "Deepslate-brick edge rows frame the light walk, as the bridge's deepslate caps frame its stone.",
          'Edge: deepslate bricks, a deepslate course under it where the ground falls away. '
          'Walk: andesite kerbs, stone-brick centre. Posts: lantern pairs on every 0.')
def p02(p):
    p.pave(edge=DEEPSLATE)
    for c in p.front_edge():
        p.under(c, DEEPSLATE)
    p.lantern_pairs()
    return [
        L('Edge row: deepslate bricks, flush', p.top((4, FRONT)), 'left'),
        L('A second deepslate course shows where the ground falls', p.face((7, FRONT), 2), 'left'),
        L('Lantern pair on every 0-line', p.post_top((10, FRONT)), 'left'),
        L('Walk: andesite kerbs, stone-brick centre', p.top((16, 0)), 'right'),
    ] + _common(p)


@proposal(3, 'plinth_edge', 'Plinth edge',
          "Cobblestone edge rows like the bridge's plinth; where the ground falls they step out below grade like its footings.",
          'Edge: cobblestone. Walk: andesite kerbs, stone-brick centre. Side: cobble course + '
          'cobblestone stair footing step, below walking level. Posts: lantern pairs on every 0.')
def p03(p):
    p.pave(edge=COBBLE)
    for c in p.front_edge():
        p.under(c, COBBLE)
        p.outside(c, COBBLE_STAIRS, facing='+z')
    p.lantern_pairs()
    return [
        L('Edge row: cobblestone, as the bridge plinth', p.top((4, FRONT)), 'left'),
        L('Footing step: cobblestone stairs, below grade', (7.5, -1.6, FRONT - 1 + 0.5), 'left'),
        L('Lantern pair on every 0-line', p.post_top((10, FRONT)), 'left'),
        L('Walk: andesite kerbs, stone-brick centre', p.top((16, 0)), 'right'),
        L('Inner edge row: cobblestone', p.top((26, 8)), 'right'),
    ] + _common(p)


def _band(p, c, base):
    if p.on_line(c, PK.POST_EVERY):
        return CHISELED
    if p.on_line(c, PK.MARK_EVERY):
        return DEEPSLATE
    return base


@proposal(4, 'bay_bands', 'Bay bands',
          "Cross bands mark the bridge's post lines on the ground (its bays were 10 blocks then, 20 now): chiseled stone at every 0, deepslate at every 5, all five rows wide.",
          'Edge: weathered stone bricks. Walk: andesite kerbs, stone-brick centre. Bands: chiseled '
          'stone bricks on the 0s (under the lantern pair), deepslate bricks on the 5s.')
def p04(p):
    p.pave(edge=lambda p, c: _band(p, c, BRICK), kerb=lambda p, c: _band(p, c, KERB),
           centre=lambda p, c: _band(p, c, PAVE))
    p.lantern_pairs()
    return [
        L('Chiseled band right across on the 0-line, lantern pair on it', p.top((10, 0)), 'left'),
        L('Deepslate band on the 5-line (x 5)', p.top((5, 0)), 'left'),
        L('Edge row: weathered stone bricks', p.top((2, FRONT)), 'left'),
        L('Deepslate band on the 5-line (x 15)', p.top((15, BACK)), 'right'),
        L('Lantern pair on the 0-line (x 20)', p.post_top((20, BACK)), 'right'),
    ] + _common(p)


@proposal(5, 'diorite_trim', 'Diorite trim',
          "Polished diorite edge rows like the voussoir rings, with a chiseled keystone set in the walk between each lantern pair.",
          'Edge: polished diorite. Walk: andesite kerbs, stone-brick centre, a chiseled stone brick '
          'in the centre on every 5. Posts: lantern pairs on every 0.')
def p05(p):
    p.pave(edge=DIORITE,
           centre=lambda p, c: CHISELED if p.on_line(c, PK.MARK_EVERY) and not p.on_line(c, PK.POST_EVERY) else PAVE)
    p.lantern_pairs()
    return [
        L('Edge row: polished diorite (the arch ring\'s stone)', p.top((3, FRONT)), 'left'),
        L('Keystone: chiseled stone brick mid-bay (x 5)', p.top((5, 0)), 'left'),
        L('Lantern pair on every 0-line', p.post_top((10, FRONT)), 'left'),
        L('Walk: andesite kerbs, stone-brick centre', p.top((15, 0)), 'right'),
    ] + _common(p)


@proposal(6, 'corbel_cornice', 'Corbel cornice',
          "Where the ground falls away, the edge row sits on the bridge's corbel course of upside-down stairs, a full brick under each post.",
          'Edge: weathered stone bricks. Walk: andesite kerbs, stone-brick centre. Side: upside-down '
          'stone-brick stairs under the edge row, full stone brick under posts. Posts: lantern pairs on every 0.')
def p06(p):
    p.pave(edge=BRICK)
    p.lantern_pairs()
    for c in p.front_edge():
        if c in p.posts:
            p.under(c, PK.bricks(c[0], PK.WALK - 2, c[1]))
        else:
            p.under(c, TRIM_STAIRS, facing='+z', half='top')
    return [
        L('Corbel course: upside-down stone-brick stairs', p.face((4, FRONT), 2), 'left'),
        L('Full stone brick under the post, as on the bridge', p.face((10, FRONT), 2), 'left'),
        L('Edge row: weathered stone bricks, flush', p.top((7, FRONT)), 'left'),
        L('Lantern pair on every 0-line', p.post_top((20, BACK)), 'right'),
        L('Walk: andesite kerbs, stone-brick centre', p.top((16, 0)), 'right'),
    ] + _common(p)


@proposal(7, 'staggered_lights', 'Staggered lights',
          "One lantern per 0-line, alternating sides, with one-brick posts on both edge rows at the 5s; an all-andesite walk.",
          'Edge: weathered stone bricks. Walk: polished andesite, all three rows. Posts: one lantern on '
          'every 0 (front on even tens, back on odd), block posts on every 5, both edge rows.')
def p07(p):
    p.pave(edge=BRICK, kerb=KERB, centre=KERB)
    for sec, along, cs in p.lines(PK.POST_EVERY):
        side = -1 if (along // PK.POST_EVERY) % 2 == 0 else 1
        for c in cs:
            if c in p.edge and p.side_of(c) == side:
                p.lantern(c)
    p.lantern(p.outer_corner())
    for c in p.edges_on(PK.POST_EVERY, PK.MARK_EVERY):
        p.marker(c)
    return [
        L('Lantern on the front edge row (x 0, 20)', p.post_top((0, FRONT)), 'left'),
        L('Block posts on both edge rows on every 5-line', p.mark_top((5, FRONT)), 'left'),
        L('Walk: polished andesite, all 3 rows', p.top((7, 0)), 'left'),
        L('Lantern on the back edge row (x 10)', p.post_top((10, BACK)), 'right'),
        L('Inner edge row: weathered stone bricks', p.top((26, 8)), 'right'),
    ] + _common(p)


@proposal(8, 'buttress_posts', 'Buttress posts',
          "Each lantern post is a little buttress: a deepslate-brick base on a cobblestone pad in the edge row, with a cobble footing step on the low side.",
          'Edge: weathered stone bricks, cobblestone under and either side of each post. Walk: andesite kerbs, stone-brick centre. '
          'Posts: lantern pairs on every 0 with a deepslate-brick bottom block; cobble course + cobblestone stair footing below grade.')
def p08(p):
    p.pave(edge=BRICK)
    p.lantern_pairs(body=DEEPSLATE)
    front = set(p.front_edge())
    for c in sorted(p.posts):
        p.surface(c, COBBLE)
        for dx, dz in PK.K.DIRS:          # the pad: a cobblestone either side in the edge row
            n = (c[0] + dx, c[1] + dz)
            if n in p.edge and n not in p.posts:
                p.surface(n, COBBLE)
        if c in front:
            p.under(c, COBBLE)
            p.outside(c, COBBLE_STAIRS, facing='+z')
    return [
        L('Post base: deepslate brick, like the buttress caps', (10.5, 0.5, FRONT + 0.0), 'left'),
        L('Cobble footing and stair step below grade', (10.5, -1.6, FRONT - 0.5), 'left'),
        L('Edge row: weathered stone bricks, a cobble pad at each post', p.top((9, FRONT)), 'left'),
        L('Lantern at walk + 3, as the bridge\'s', p.post_top((20, BACK)), 'right'),
        L('Walk: andesite kerbs, stone-brick centre', p.top((16, 0)), 'right'),
    ] + _common(p)


@proposal(9, 'mossy_lane', 'Mossy lane',
          "An old, mossy path: mossy stone-brick edge rows and a heavily weathered walk, like the bridge's oldest masonry.",
          'Edge: mossy stone bricks, a mossy course under it where the ground falls. Walk: andesite kerbs, '
          'stone-brick centre in a heavy moss-and-crack mix. Posts: lantern pairs on every 0, mossy block posts on every 5.')
def p09(p):
    p.pave(edge='mossy_stone_bricks', weather=MOSSY_MIX)
    for c in p.front_edge():
        p.under(c, PK.bricks(c[0], PK.WALK - 2, c[1], MOSSY_MIX))
    p.lantern_pairs()
    for c in p.edges_on(PK.POST_EVERY, PK.MARK_EVERY):
        p.marker(c, 'mossy_stone_bricks')
    return [
        L('Edge row: mossy stone bricks', p.top((3, FRONT)), 'left'),
        L('Mossy block post on the 5-line', p.mark_top((5, FRONT)), 'left'),
        L('Lantern pair on every 0-line', p.post_top((10, FRONT)), 'left'),
        L('Walk: heavy moss and cracks', p.top((17, 0)), 'right'),
        L('Weathered side course where the ground falls', p.face((22, FRONT), 2), 'right'),
    ] + _common(p)


def _chevron(p, c):
    sec, along, across = p.where(c)
    if along is None:
        return CHISELED if c in p.line and c == PK.CORNER else PAVE
    return KERB if (along - abs(across)) % 2 == 0 else PAVE


@proposal(10, 'chevron_walk', 'Chevron walk',
          "A chevron of andesite and stone brick runs down the walk, with chiseled stone inlays flush in the edge rows on the 5s.",
          'Edge: weathered stone bricks, chiseled stone bricks on every 5. Walk: polished andesite and stone '
          'bricks in a chevron, chiseled at the bend. Posts: lantern pairs on every 0.')
def p10(p):
    p.pave(edge=lambda p, c: CHISELED if p.on_line(c, PK.MARK_EVERY) else BRICK,
           kerb=_chevron, centre=_chevron)
    p.lantern_pairs()
    return [
        L('Walk: andesite / stone-brick chevrons', p.top((3, 0)), 'left'),
        L('Chiseled inlay in the edge row on the 5s', p.top((5, FRONT)), 'left'),
        L('Lantern pair on every 0-line', p.post_top((10, FRONT)), 'left'),
        L('Chiseled at the bend', p.top(PK.CORNER), 'right'),
        L('Inner edge row: weathered stone bricks', p.top((26, 8)), 'right'),
    ]


# ================================================================== build and render
def build(prop):
    p = PK.Piece()
    labels = prop.lay(p)
    return p, labels


def single(prop, p, labels):
    path = f'{OUT}/{prop.file}.png'
    render(p.w, iso('front-left', **ISO), path, labels=labels, style=st(), min_long_side=SINGLE_LONG,
           title=f'Path proposal {prop.num}: {prop.name}',
           note=f'{prop.idea}\n{prop.blocks}\n5 wide: 3-wide walk + a flush edge row each side; no curb, no railing.')
    return path


def _wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    return lines + [cur]


def headed_tile(prop, img_path, out):
    """A sheet tile: big number and name over the picture, the one-line idea under it."""
    im = Image.open(img_path).convert('RGB')
    im = im.resize((TILE_W, round(im.height * TILE_W / im.width)), Image.LANCZOS)
    probe = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    fi = font(HEAD_IDEA, bold=False)
    idea = _wrap(probe, prop.idea, fi, TILE_W - 40)
    head = HEAD_NUM + 30
    foot = 16 + len(idea) * (HEAD_IDEA + 10)
    T = Image.new('RGB', (TILE_W, head + im.height + foot), (250, 249, 246))
    d = ImageDraw.Draw(T)
    fn, fm = font(HEAD_NUM), font(HEAD_NAME)
    num = str(prop.num)
    nw = d.textlength(num, font=fn)
    box = (16, 14, 16 + max(nw + 36, HEAD_NUM + 10), 14 + HEAD_NUM + 6)
    d.rounded_rectangle(box, radius=18, fill=(52, 58, 66))
    d.text(((box[0] + box[2] - nw) / 2, box[1] - 4), num, fill=(255, 255, 255), font=fn)
    d.text((box[2] + 24, box[1] + (HEAD_NUM - HEAD_NAME) / 2), prop.name, fill=(30, 30, 30), font=fm)
    T.paste(im, (0, head))
    y = head + im.height + 8
    for t in idea:
        d.text((20, y), t, fill=(60, 60, 60), font=fi)
        y += HEAD_IDEA + 10
    T.save(out)
    return out


def sheet(tiles, out, title, note):
    ims = [Image.open(t).convert('RGB') for t in tiles]
    rows = [ims[i:i + SHEET_COLS] for i in range(0, len(ims), SHEET_COLS)]
    W = SHEET_COLS * TILE_W + (SHEET_COLS + 1) * GAP
    probe = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    fn = font(HEAD_IDEA, bold=False)
    lines = [ln for para in note.split('\n') for ln in _wrap(probe, para, fn, W - 2 * GAP)]
    head = GAP + SHEET_TITLE + 20 + len(lines) * (HEAD_IDEA + 10) + GAP
    hs = [max(i.height for i in r) for r in rows]
    S = Image.new('RGB', (W, head + sum(hs) + GAP * len(rows)), BG)
    d = ImageDraw.Draw(S)
    d.text((GAP, GAP), title, fill=(30, 30, 30), font=font(SHEET_TITLE))
    for k, t in enumerate(lines):
        d.text((GAP, GAP + SHEET_TITLE + 20 + k * (HEAD_IDEA + 10)), t, fill=(70, 70, 70), font=fn)
    y = head
    for r, h in zip(rows, hs):
        x = GAP
        for i in r:
            S.paste(i, (x, y))
            x += TILE_W + GAP
        y += h + GAP
    S.save(out)
    print(f'wrote {out}  {S.width}x{S.height}')


NOTE = ('Every one: 5 wide = a 3-wide walk + a flush 1-block edge row each side, no curb, no railing, '
        "light posts on the edge rows (the bridge's lantern post). Same test piece: a run over x -3..25 "
        '(0-lines 0, 10, 20; 5-lines 5, 15, 25), a 90° bend, ground falling 2 in front. All blocks from the bridge.')


def main():
    os.makedirs(TILES, exist_ok=True)
    iso_tiles, plan_tiles = [], []
    for prop in PROPOSALS:
        p, labels = build(prop)
        single(prop, p, labels)
        raw = f'{TILES}/{prop.num:02d}_iso_raw.png'
        render(p.w, iso('front-left', **ISO), raw, style=st(), min_long_side=TILE_W * 2)
        iso_tiles.append(headed_tile(prop, raw, f'{TILES}/{prop.num:02d}_iso.png'))
        raw = f'{TILES}/{prop.num:02d}_plan_raw.png'
        render(p.w, ortho('top'), raw, style=st(), min_long_side=TILE_W * 2,
               clip={'x': (PK.RUN_X0 - 1, PK.CORNER[0] + 4), 'z': (PK.FALL_Z - 1, PK.BRANCH_Z1 + 1)})
        plan_tiles.append(headed_tile(prop, raw, f'{TILES}/{prop.num:02d}_plan.png'))
    sheet(iso_tiles, f'{OUT}/path_proposals_sheet.png', 'Greymantle path: 10 proposals', NOTE)
    sheet(plan_tiles, f'{OUT}/path_proposals_plan_sheet.png', 'Greymantle path: 10 proposals from above',
          NOTE + '\nTop view: x to the right; the run\'s low (front) side is along the bottom, the bend heads up the page (+z).')


if __name__ == '__main__':
    main()
