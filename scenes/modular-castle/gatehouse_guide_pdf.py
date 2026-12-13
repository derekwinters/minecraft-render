"""Assemble the gatehouse build guide PDF from gatehouse_guide.py's output.

    python -m blockrender scenes/modular-castle/gatehouse_guide.py   # renders + BOM
    python scenes/modular-castle/gatehouse_guide_pdf.py [OUT_DIR]

Reads out/gatehouse_guide_*.png and out/gatehouse_guide_bom.json, writes
out/gatehouse_build_guide.pdf and, with OUT_DIR, copies the PDF and the key
PNGs there. Uses ReportLab (as the kit materials PDF did); it is NOT a
dependency of the repo (blockrender stays Pillow + numpy), only of this
assembly script.
"""
import json
import os
import shutil
import sys

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (Image as RLImage, KeepTogether, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle, ListFlowable,
                                ListItem)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'out')
PDF = os.path.join(OUT, 'gatehouse_build_guide.pdf')
TITLE = 'Modular castle: gatehouse build guide'

PAGE_W, PAGE_H = landscape(letter)
MARGIN = 0.6 * inch
TEXT_W = PAGE_W - 2 * MARGIN
DARK = colors.HexColor('#3a3a40')
BAND = colors.HexColor('#e6e0d2')
GRIDC = colors.HexColor('#b8b4aa')

SS = dict(
    h1=ParagraphStyle('h1', fontName='Helvetica-Bold', fontSize=20, leading=24, spaceAfter=6),
    h2=ParagraphStyle('h2', fontName='Helvetica-Bold', fontSize=14, leading=18, spaceBefore=4,
                      spaceAfter=4),
    h3=ParagraphStyle('h3', fontName='Helvetica-Bold', fontSize=11.5, leading=14, spaceBefore=6,
                      spaceAfter=2),
    body=ParagraphStyle('body', fontName='Helvetica', fontSize=10, leading=13, alignment=TA_LEFT),
    small=ParagraphStyle('small', fontName='Helvetica', fontSize=9, leading=11.5),
    cell=ParagraphStyle('cell', fontName='Helvetica', fontSize=9.5, leading=11.5),
    cellb=ParagraphStyle('cellb', fontName='Helvetica-Bold', fontSize=9.5, leading=11.5,
                         textColor=colors.white),
)


def P(text, st='body'):
    return Paragraph(text, SS[st])


def img(name, width=TEXT_W, max_h=None):
    path = os.path.join(OUT, f'gatehouse_guide_{name}.png')
    w, h = Image.open(path).size
    s = width / w
    if max_h and h * s > max_h:
        s = max_h / h
    return RLImage(path, w * s, h * s)


def table(rows, widths, head=True, bold_last=False, align_right_from=None):
    data = [[c if not isinstance(c, str) else P(c, 'cellb' if (head and i == 0) else 'cell')
             for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    st = [('GRID', (0, 0), (-1, -1), 0.4, GRIDC), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
          ('TOPPADDING', (0, 0), (-1, -1), 1.5), ('BOTTOMPADDING', (0, 0), (-1, -1), 1.5)]
    if head:
        st.append(('BACKGROUND', (0, 0), (-1, 0), DARK))
    if bold_last:
        st.append(('BACKGROUND', (0, -1), (-1, -1), BAND))
    t.setStyle(TableStyle(st))
    return t


def steps(items):
    return ListFlowable([ListItem(P(t), leftIndent=14, value=i + 1) for i, t in enumerate(items)],
                        bulletType='1', bulletFontName='Helvetica-Bold', bulletFontSize=10,
                        leftIndent=16)


def footer(c, doc):
    c.saveState()
    c.setFont('Helvetica', 8.5)
    c.setFillColor(colors.HexColor('#777777'))
    c.drawString(MARGIN, 0.4 * inch, TITLE)
    c.drawRightString(PAGE_W - MARGIN, 0.4 * inch, f'Page {doc.page}')
    c.restoreState()


NICE = {'stone_bricks': 'Stone bricks', 'cracked_stone_bricks': 'Cracked stone bricks',
        'mossy_stone_bricks': 'Mossy stone bricks', 'cobblestone': 'Cobblestone',
        'polished_diorite': 'Polished diorite', 'polished_diorite_stairs': 'Polished diorite stairs',
        'deepslate_brick_stairs': 'Deepslate brick stairs', 'deepslate_tiles': 'Deepslate tiles',
        'deepslate_tile_stairs': 'Deepslate tile stairs', 'chiseled_stone_bricks':
        'Chiseled stone bricks', 'glass_pane': 'Glass pane', 'iron_bars': 'Iron bars',
        'torch': 'Torch', 'red_banner': 'Red banner'}


def stacks(n):
    s, r = divmod(n, 64)
    return f'{r}' if not s else f'{s} x 64' + (f' + {r}' if r else '')


def build(d):
    g = d['g']
    cx, cz = d['cell']
    x0, x1, bz0, bz1 = d['body']
    (tl0, tl1), (tr0, tr1) = d['towers']
    tz0, T, TT = d['tz0'], d['T'], d['TT']
    ax0, ax1 = d['passage']
    xm = (ax0 + ax1) // 2
    walk = d['walk']
    wz0, wz1 = d['walk_z']
    vis = d['vision']
    stg = {s['n']: s for s in d['stages']}

    def lx(x):
        return x - cx

    def lz(z):
        return z - cz

    def ly(y):
        return f'g{y - g:+d}' if y != g else 'g'

    def W(x=None, y=None, z=None):
        """'x 57 (1)' style: world with the local value in brackets."""
        out = []
        if x is not None:
            out.append(f'x {x} ({lx(x)})')
        if y is not None:
            out.append(f'y {y} ({ly(y)})')
        if z is not None:
            out.append(f'z {z} ({lz(z)})')
        return ', '.join(out)

    def R(a, b, f):
        return f'{a}..{b} ({f(a)}..{f(b)})'

    story = []
    # ------------------------------------------------------------ cover
    story += [P(TITLE, 'h1'),
              P('The gatehouse of Derek\'s modular castle as currently approved for the v10 '
                '64 x 64 starting ward (front curtain, gate plot). Built exactly as the kit\'s '
                '<b>kit.gatehouse</b> builds it (scenes/modular-castle/kit.py), placed as '
                '<b>vision.py</b> places it. Block counts come from the built world. Sizes are '
                'design proposals; open points are listed on the last page.'),
              Spacer(1, 6), img('iso', max_h=3.4 * inch), Spacer(1, 6)]
    facts = [
        ['Item', 'Value'],
        ['Location', f'v10 ward, front curtain, centred on the gate plot (2, 0) (front, '
                     f'centre-right). Front wall cell origin x {cx}, z {cz}.'],
        ['Coordinates', f'World x, y, z as in vision.py. Local (in brackets) = the catalog\'s '
                        f'frame: x - {cx}, z - {cz}, y relative to g = {g}.'],
        ['Footprint', f'13 x 9 overall: x {R(x0, x1, lx)}, z {R(tz0, bz1, lz)}. Body 13 wide x '
                      f'7 deep (z {R(bz0, bz1, lz)}); two flanking towers 3 x 3 in front '
                      f'(x {tl0}..{tl1} and {tr0}..{tr1}, z {tz0}..{bz0}).'],
        ['Passage', f'3 wide x 4 high: x {R(ax0, ax1, lx)}, y {g}..{g + 3}, front to back.'],
        ['Levels', f'Ground floor g = y {g} (floor blocks at y {g - 1}). Slab y {g + 4}..{g + 5}. '
                   f'Upper floor y {walk} (g+6) = the wall walk. Roof deck slab y {g + 10}..{T}, '
                   f'deck g+12 = y {T + 1}. Tower walls to y {TT - 1}, tower deck g+18 = y {TT + 1}. '
                   f'Highest block y {TT + 2} (tower merlons).'],
        ['Colourway', 'Light. Accent A polished diorite: arch voussoirs and all machicolation '
                      'corbels. Accent B deepslate bricks: the 4 arch springers (stairs). Body '
                      'stone bricks (plain / cracked / mossy), base cobblestone, roof deepslate '
                      'tiles, red banners.'],
        ['Blocks', f'{d["structure_above_g"]:,} above the foundation (fixed) + foundation '
                   f'(site dependent). v10 ward total {vis["total"]:,} = published '
                   f'{d["published_total"]:,}.'],
    ]
    story.append(table(facts, [1.15 * inch, TEXT_W - 1.15 * inch]))
    story.append(PageBreak())

    # ------------------------------------------------------------ materials
    names = list(vis['blocks'].keys())
    rows = [['Block'] + [f'S{n}' for n in range(1, 8)] + ['Total (v10)', 'Stacks of 64']]
    for n in names:
        r = [NICE.get(n, n)]
        for s in range(1, 8):
            v = stg[s]['blocks'].get(n, 0)
            if s == 1 and n == 'cobblestone':
                v = vis['foundation']
            r.append(str(v) if v else '-')
        r += [f'{vis["blocks"][n]:,}', stacks(vis['blocks'][n])]
        rows.append(r)
    tot = [vis['foundation']] + [stg[s]['total'] for s in range(2, 8)]
    rows.append(['<b>Total</b>'] + [f'<b>{t:,}</b>' for t in tot] + [f'<b>{vis["total"]:,}</b>', ''])
    # consistency: stage counts (with the v10 foundation) must add up to vision.py's count
    for n in names:
        s_sum = sum(stg[s]['blocks'].get(n, 0) for s in range(2, 8)) + \
            (vis['foundation'] if n == 'cobblestone' else 0)
        assert s_sum == vis['blocks'][n], n
    assert sum(tot) == vis['total'] == d['published_total']
    cw = [2.3 * inch] + [0.62 * inch] * 7 + [1.1 * inch, 1.4 * inch]
    story += [P('Materials', 'h2'),
              P(f'Counted block by block from the built world (a door would count once; terrain '
                f'excluded). Columns S1..S7 are the build stages on the following pages. The '
                f'totals are the v10 ward\'s, which match the published bill '
                f'(vision_materials.md, kit_building_materials.pdf): <b>{vis["total"]:,}</b>.'),
              Spacer(1, 4), table(rows, cw, bold_last=True), Spacer(1, 8),
              P('Check against the published 1,457', 'h3'),
              P(f'Everything from the base course up (stages 2 to 7) is <b>{d["structure_above_g"]:,} '
                f'blocks</b> and is block-for-block identical in this guide\'s build and in '
                f'vision.py\'s v10 ward (checked by rebuilding the ward). Only the foundation '
                f'(stage 1, cobblestone) depends on the ground:'),
              table([['Foundation case', 'Foundation', 'Total'],
                     [f'v10 ward as published (the gate plot\'s pad already fills under rows '
                      f'z 24..27; {vis["pads_under"]} cells at y {g - 1} there belong to the pad '
                      f'and lane, not the gatehouse)', f'{vis["foundation"]}',
                      f'<b>{vis["total"]:,}</b>'],
                     [f'Built first on the bare v10 hill (terrain {d["terrain"]["min"]}..'
                      f'{d["terrain"]["max"]} under the footprint; 3 to 6 deep): every one of '
                      f'the 117 columns from the ground up to y {g - 1} (as drawn in stage 1)',
                      f'{d["foundation"]}', f'{d["grand_total"]:,}'],
                     [f'Level ground at y {g - 1} (one layer of 13 x 9)', '117',
                      f'{d["level_ground_total"]:,}']],
                    [6.6 * inch, 1.2 * inch, TEXT_W - 7.8 * inch]),
              Spacer(1, 4),
              P(f'So the difference between this guide\'s stage-1 picture ({d["grand_total"]:,}) and '
                f'1,457 is only foundation cobblestone ({d["foundation"] - vis["foundation"]}): who '
                f'fills the ground under the back rows (the gate plot pad, or the gatehouse). The '
                f'hill thread\'s "level ground" figure (1,202) and this table agree as well.',
                'small'),
              P('Stone-brick mix: the kit weathers the body by a fixed hash of each position '
                '(about 70 % plain, 18 % cracked, 12 % mossy). Any similar random mix is fine; '
                'the three together are 848 blocks.', 'small'),
              PageBreak()]

    # ------------------------------------------------------------ stages
    S = {}
    S[1] = dict(plans=['plan_y08'], steps=[
        f'Mark out the footprint: 13 blocks along x ({R(x0, x1, lx)}) by 9 along z '
        f'({R(tz0, bz1, lz)}). The front 3 rows (z {tz0}..{bz0 - 1}) are only built at the two '
        f'tower squares later; the strip between them (x {tl1 + 1}..{tr0 - 1}) is the landing in '
        f'front of the gate.',
        f'Fill every one of the 117 columns with <b>cobblestone</b> from solid ground up to and '
        f'including <b>y {g - 1}</b> (local -1). Where the ground is higher than y {g - 1}, dig '
        f'down so that y {g} and above are clear and put one cobblestone at y {g - 1}.',
        f'On the v10 hill the ground falls toward the front: columns are 3 to 6 blocks deep, '
        f'deepest at the front-left (down to y 3). In the v10 ward the gate plot\'s pad '
        f'already fills the back rows (z 24..27), which is why the published bill has only '
        f'{vis["foundation"]} foundation blocks.',
        'The top of this pad is the floor of the passage and of the ground floor; the kit '
        'puts no other floor there.',
        f'The curtain on both sides (x up to {x0 - 1} and from {x1 + 1}, z 22..25) is a separate '
        'piece with its own plinth and batter; it is drawn for context only and is not in this '
        'bill.'])
    S[2] = dict(plans=['plan_y09', 'plan_y10', 'plan_y12'], steps=[
        f'<b>Base course, y {g} (g)</b>: one ring of <b>cobblestone</b> round the body '
        f'(x {x0}..{x1}, z {bz0}..{bz1}) and round each tower (x {tl0}..{tl1} / {tr0}..{tr1}, '
        f'z {tz0}..{bz0}). Leave the passage x {ax0}..{ax1} open in the front wall (z {bz0}) and '
        f'the back wall (z {bz1}), and leave the middle of each tower empty: a 1 x 1 shaft at '
        f'{W(x=tl0 + 1, z=tz0 + 1)} and {W(x=tr0 + 1, z=tz0 + 1)}. 40 cobblestone.',
        f'<b>Walls, y {g + 1}..{g + 3}</b> (3 rows): the same rings in <b>stone bricks</b> '
        f'(mixed plain / cracked / mossy). The inside of the body stays one open space, '
        f'x {x0 + 1}..{x1 - 1}, z {bz0 + 1}..{bz1 - 1}, with the passage running straight '
        f'through it.',
        f'<b>Arrow slits</b>: in each tower leave two blocks of air in rows y {g + 1}..{g + 2}: one '
        f'in the front face ({W(x=tl0 + 1, z=tz0)} and {W(x=tr0 + 1, z=tz0)}) and one in the '
        f'outer side face ({W(x=tl0, z=tz0 + 1)} and {W(x=tr1, z=tz0 + 1)}).',
        f'<b>Arch, on both faces</b> (front z {bz0}, back z {bz1}): <b>polished diorite</b> jambs '
        f'at x {ax0 - 1} and x {ax1 + 1}, rows y {g + 1}..{g + 4}; head row y {g + 4}: polished '
        f'diorite at x {ax0} and {ax1} with a <b>chiseled stone brick</b> keystone at x {xm}; a '
        f'polished diorite tip at x {xm}, y {g + 5}. (11 diorite + 1 keystone per face; the head '
        f'and tip sit in the slab rows, set them now.)',
        f'<b>Springers</b> (accent B): on each face, one <b>deepslate brick stair</b> upside down '
        f'at x {ax0}, y {g + 3} (back to -x) and one at x {ax1}, y {g + 3} (back to +x), with one '
        f'<b>iron bar</b> between them at x {xm}. 4 stairs, 2 bars. The passage is then 3 wide '
        f'and 4 high (y {g}..{g + 3}).'])
    S[3] = dict(plans=['plan_y13'], steps=[
        f'<b>Slab rows y {g + 4} and y {g + 5}</b>: fill the whole body solid, 13 x 7 '
        f'(x {x0}..{x1}, z {bz0}..{bz1}), in stone bricks, round the arch blocks already placed. '
        f'This is the passage ceiling and the upper floor (2 thick, as every floor in the kit).',
        f'Keep the towers rising as rings with the 1 x 1 shaft open (no slits in these rows).',
        'The kit leaves no hatch, stair or ladder through this slab: the upper floor is reached '
        'only from the wall walk (see the open questions).'])
    S[4] = dict(plans=['plan_y15', 'plan_y16'], steps=[
        f'<b>Walls y {walk}..{walk + 3}</b> (4 rows, the upper storey\'s clear height) on the body '
        f'ring; the upper floor is one room, inside x {x0 + 1}..{x1 - 1}, z {bz0 + 1}..{bz1 - 1} '
        f'(11 x 5), walking on the slab at y {walk}.',
        f'<b>Wall-walk doors</b>: in both side walls leave an opening 2 wide and 3 high at '
        f'z {R(wz0, wz1, lz)}, y {walk}..{walk + 2}: at x {x0} ({lx(x0)}) and x {x1} '
        f'({lx(x1)}). They line up with the curtain\'s 2-wide walk (rows z {wz0}..{wz1}, '
        f'walking surface y {walk}), so the walk runs straight through the upper floor.',
        f'<b>Windows</b>: <b>glass panes</b> at x {xm - 2} and x {xm + 2}, rows y {walk + 1}..'
        f'{walk + 2}, in the front wall (z {bz0}) and in the back wall (z {bz1}). 8 panes.',
        f'<b>Towers</b>: keep rising; second pair of slits at rows y {walk + 1}..{walk + 2}, same '
        f'places as on the ground storey.'])
    S[5] = dict(plans=['plan_y20', 'plan_y21', 'plan_y22'], steps=[
        f'<b>Roof deck slab, y {g + 10} and y {T}</b>: fill the body solid, 13 x 7. y {T} is the '
        f'top wall row (g+11). Towers keep rising as rings.',
        f'<b>Machicolation corbels, y {T}</b> (accent A): a ring of <b>polished diorite stairs, '
        f'upside down</b>, one block outside the body (x {x0 - 1}..{x1 + 1} along z {bz0 - 1} and '
        f'z {bz1 + 1}; z {bz0}..{bz1} along x {x0 - 1} and x {x1 + 1}), back of each stair against '
        f'the wall. Skip the cells the towers already fill. 40 stairs in the kit, of which 2 land '
        f'inside the tower shafts (hidden; see open questions).',
        f'<b>Parapet, y {T + 1}</b>: stone bricks on that same ring (x {x0 - 1}..{x1 + 1}, '
        f'z {bz0 - 1}..{bz1 + 1}), wherever it is still empty.',
        f'<b>Merlons, y {T + 2}</b>: on the ring, every other block (the kit uses the blocks where '
        f'x + z is even) and always on the 4 corners.',
        f'Tower walls reach y {T + 2} in this stage; the third pair of slits is at rows '
        f'y {T + 2}..{T + 3} (y {T + 2} here, y {T + 3} in stage 6).',
        f'Once the roof is on (stage 7) the only open deck is a 1-wide strip on top of the front '
        f'wall: z {bz0}, x {tl1 + 1}..{tr0 - 1}, at y {T + 1}, behind the front parapet.'])
    S[6] = dict(plans=['plan_y26', 'plan_y27'], steps=[
        f'<b>Tower walls y {T + 3}..{TT - 1}</b>: carry both 3 x 3 rings up, shaft still open, '
        f'slits at y {T + 3} (the top of the third pair).',
        f'<b>Tower deck, y {TT}</b> (g+17): fill each tower solid 3 x 3, closing the shaft.',
        f'<b>Tower corbels, y {TT}</b> (accent A): polished diorite stairs upside down, one out '
        f'round each tower: a 5 x 5 ring (x {tl0 - 1}..{tl1 + 1} and {tr0 - 1}..{tr1 + 1}, '
        f'z {tz0 - 1}..{bz0 + 1}). 16 per tower, 32 in all.',
        f'<b>Tower parapet, y {TT + 1}</b>: stone bricks on the 5 x 5 ring; the 3 x 3 inside is '
        f'the tower deck (g+18). <b>Merlons, y {TT + 2}</b>: every other block, corners solid.',
        'There is no stair, ladder or door to the tower decks in the kit (open question).'])
    S[7] = dict(plans=[], steps=[
        f'<b>Hipped slate roof</b>, inside the body parapet: ring 1 at y {T + 1}: <b>deepslate '
        f'tile stairs</b> on the rim of x {x0}..{x1}, z {bz0 + 1}..{bz1}, each stair\'s back to '
        f'the middle (34 stairs). Ring 2 at y {T + 2}: x {x0 + 1}..{x1 - 1}, z {bz0 + 2}..'
        f'{bz1 - 1} (26 stairs). Cap at y {T + 3}: <b>deepslate tiles</b> over x {x0 + 2}..'
        f'{x1 - 2}, z {bz0 + 3}..{bz1 - 2} (9 x 2 = 18). The roof is hollow underneath.',
        f'<b>Portcullis</b> (shown raised): <b>iron bars</b> at x {ax0}..{ax1}, '
        f'{W(y=g + 3, z=bz0 + 1)}, just inside the front arch. 3 bars. The kit gives no '
        f'mechanism and no lowered position.',
        f'<b>Banners</b>: a <b>red banner</b> on each face over the gate, {W(x=xm, y=g + 9)}: on '
        f'the front wall at z {bz0 - 1} and on the back wall at z {bz1 + 1}.',
        f'<b>Torches</b>: wall torches beside both arches at y {g + 2}: x {ax0 - 1} and x '
        f'{ax1 + 1}, in front of the front face (z {bz0 - 1}) and the back face (z {bz1 + 1}).'])
    for s in range(1, 8):
        st = stg[s]
        cnt = dict(st['blocks'])
        tot_s = st['total']
        if s == 1:
            cnt = {'cobblestone': vis['foundation']}
            tot_s = vis['foundation']
        mat = ', '.join(f'{v} {NICE.get(k, k).lower()}' for k, v in cnt.items())
        if s == 1:
            mat += (f' (v10 ward; {d["foundation"]} if built first on the bare hill, 117 on level '
                    f'ground)')
        head = [P(f'Stage {s}: {st["name"]}', 'h2'),
                P(f'<b>Blocks in this stage ({tot_s:,}):</b> {mat}.', 'small'), Spacer(1, 4),
                img(f'stage{s}', max_h=3.6 * inch)]
        story.append(KeepTogether(head))
        story += [P('Steps', 'h3'), steps(S[s]['steps'])]
        pls = S[s]['plans']
        for i in range(0, len(pls), 2):
            story.append(PageBreak())
            story.append(P(f'Stage {s}: layer plans' + (' (continued)' if i else '') +
                           ' (one layer each; world coordinates on the rulers, local z in '
                           'brackets; local x = world x - 56)', 'h3'))
            for pl in pls[i:i + 2]:
                story += [img(pl, max_h=3.25 * inch), Spacer(1, 4)]
        story.append(PageBreak())

    # ------------------------------------------------------------ reference
    story += [P('Reference: elevation and sections', 'h2'),
              img('front', max_h=6.4 * inch), PageBreak(),
              img('section_x', max_h=6.9 * inch), PageBreak(),
              img('section_z', max_h=3.2 * inch), Spacer(1, 8),
              img('iso_ward', max_h=3.2 * inch), PageBreak()]

    # ------------------------------------------------------------ open questions
    oq = [
        '<b>Interior fit-out not chosen.</b> The kit shell is two empty rooms: the ground floor '
        'is one open space with the passage running through it (no partitions, no doors), the '
        'upper floor one 11 x 5 room. The interiors thread proposed a fit-out '
        '(interiors_modules.gatehouse: gatekeeper\'s room left, guardroom right, partitions at '
        'local x 5 and 9 with doors, an armory upstairs from rooms.gatehouse_armory), but it is '
        'not in the v10 vision build or its 1,457 count. Decide whether to use it.',
        '<b>No way between the floors.</b> No stair, ladder or hatch joins the ground floor and '
        'the upper floor; the upper floor is reached only from the wall walk. (The interiors '
        'proposal adds a ladder at local (11, 4) through a 1 x 1 hatch.)',
        '<b>No way onto the roof deck or the tower tops.</b> The deck slab is solid, the towers '
        'are sealed 1 x 1 hollow shafts with no door, and nothing leads to the tower decks '
        '(g+18). The tower slits look into an empty shaft.',
        f'<b>The "roof deck" is mostly roof.</b> The hipped roof covers almost the whole deck; '
        f'what stays walkable is a 7 x 1 strip on the front wall (z {bz0}, x {tl1 + 1}..'
        f'{tr0 - 1}). The catalog\'s "roof deck walks at g+12" overstates it.',
        '<b>Portcullis mechanism undefined.</b> The kit only shows a raised row of iron bars; there '
        'is no lowered state, mechanism (pistons, doors, fence gates) or gate leaf. As built the '
        'passage cannot be closed.',
        '<b>Ground-floor surface undefined.</b> The kit puts no floor at y 8; the foundation top is '
        'the floor. In vision.py\'s ward the gate plot\'s lane gravel shows through inside the '
        'gatehouse (rows z 24..25 and x 57 at z 26..27).',
        '<b>Foundation depth on the hill.</b> It depends on the terrain: 117 on level ground, 372 '
        'in the published v10 ward, 553 if the gatehouse is built before the gate plot pad; the '
        'hill thread\'s terraced hill (hill_notes.md) gives 1,206 in all. No batter is specified for the '
        'gatehouse plinth (the curtain has one), and the approach in front of the gate (the ramp '
        'down to the field, any ditch or bridge) is outside this guide.',
        f'<b>Lane spill.</b> The 13-wide body puts 2 columns (x {x0}, z 26..27) into the gate '
        'plot\'s west lane. Known since v8; a 12-wide body would fix it; not decided.',
        f'<b>"13 x 9" vs "13 x 7".</b> Not a real conflict: the body is 13 x 7 (z {bz0}..{bz1}, '
        f'local -1..5) in the code and in the catalog\'s module table; 13 x 9 is the whole '
        f'footprint with the towers (z {tz0}..{bz1}), which is what the materials PDF calls '
        f'"Body 13 x 9" and the catalog\'s layout section lists as "body x 57..69, z 19..27". '
        f'Suggest wording both as "footprint 13 x 9, body 13 x 7".',
        '<b>Hidden corbels.</b> The kit\'s body corbel ring also puts one polished diorite stair '
        f'inside each tower shaft at y {T} (x {tl0 + 1} / {tr0 + 1}, z {tz0 + 1}). They are counted '
        'in the 1,457 but cannot be seen; a builder can skip them (2 blocks).',
        '<b>Walk step east of the gatehouse (hill version only).</b> The hill thread\'s layout '
        'steps the front walk +3 at x 72, just east of the gatehouse (a 2-wide stair on the walk). '
        'The v10 vision keeps the front walk level at y 15; this guide follows v10.',
        '<b>Colourway swap.</b> Light is used here. A dark gatehouse would turn the 94 diorite '
        'pieces into deepslate bricks and the 4 springers into polished diorite stairs.',
    ]
    story += [P('Not yet defined / open questions', 'h2'),
              P('Things the code and the specs leave open. The guide builds what the kit builds and '
                'does not guess at these.'), Spacer(1, 4), steps(oq)]
    return story


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else None
    with open(os.path.join(OUT, 'gatehouse_guide_bom.json')) as f:
        d = json.load(f)
    doc = SimpleDocTemplate(PDF, pagesize=landscape(letter), leftMargin=MARGIN, rightMargin=MARGIN,
                            topMargin=MARGIN, bottomMargin=0.7 * inch, title=TITLE,
                            author='modular-castle', subject='Gatehouse build guide (v10 ward)')
    doc.build(build(d), onFirstPage=footer, onLaterPages=footer)
    print('wrote', PDF)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        shutil.copy(PDF, os.path.join(out_dir, os.path.basename(PDF)))
        keys = ['iso', 'iso_ward', 'front', 'section_x', 'section_z'] + \
            [f'stage{s}' for s in range(1, 8)]
        for k in keys:
            shutil.copy(os.path.join(OUT, f'gatehouse_guide_{k}.png'), out_dir)
        for name in sorted(os.listdir(OUT)):
            if name.startswith('gatehouse_guide_plan_') or name == 'gatehouse_guide_bom.md':
                shutil.copy(os.path.join(OUT, name), out_dir)
        print('copied to', out_dir)


if __name__ == '__main__':
    main()
