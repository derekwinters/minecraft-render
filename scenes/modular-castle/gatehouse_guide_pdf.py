"""Assemble the gatehouse build guide PDF (world coordinates) from
gatehouse_guide.py's output.

    python -m blockrender scenes/modular-castle/gatehouse_guide.py   # renders + BOM
    python scenes/modular-castle/gatehouse_guide_pdf.py [OUT_DIR]

or both in one step (and with another walking Y / gate direction):

    python scenes/modular-castle/gatehouse_guide_world.py OUT_DIR [--walk-y 64] [--facing N]

Reads out/gatehouse_guide_*.png and out/gatehouse_guide_bom.json, writes
out/gatehouse_build_guide_world.pdf and, with OUT_DIR, copies the PDF and the
PNGs there. Every coordinate comes from gatehouse_world.py (the design ->
world mapping, the same module the scene used; the two are checked to
agree). Uses ReportLab; it is NOT a dependency of the repo (blockrender stays
Pillow + numpy), only of this assembly script.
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

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'out')
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import gatehouse_world as GW                  # noqa: E402

PDF = os.path.join(OUT, 'gatehouse_build_guide_world.pdf')
TITLE = 'Modular castle: gatehouse build guide (world coordinates)'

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




def corners(wb):
    """World box -> 'NW X, Z / NE ... / SW ... / SE ...' (compass in world terms)."""
    X0, X1, Z0, Z1 = wb
    return (f'NW {X0}, {Z0} &nbsp; NE {X1}, {Z0}<br/>SW {X0}, {Z1} &nbsp; SE {X1}, {Z1}')


def build(d):
    wd = d['world']
    assert wd['summary'] == GW.summary(), (wd['summary'], GW.summary())
    g = d['g']
    x0, x1, bz0, bz1 = d['body']
    (tl0, tl1), (tr0, tr1) = d['towers']
    tz0, T, TT = d['tz0'], d['T'], d['TT']
    ax0, ax1 = d['passage']
    xm = (ax0 + ax1) // 2
    walk = d['walk']
    wz0, wz1 = d['walk_z']
    vis = d['vision']
    stg = {s['n']: s for s in d['stages']}
    X_, Z_, Y_, XZ, YW, CP, fx = GW.tx, GW.tz, GW.ty, GW.txz, GW.Y, GW.compass, GW.fx
    FIELD, WARD = CP('-z'), CP('+z')
    WEST, EAST = CP('-x'), CP('+x')
    boxes = {b['key']: b for b in wd['boxes']}

    def wr(key):
        b = boxes[key]['world']
        return f'X {b[0]}..{b[1]}, Z {b[2]}..{b[3]}'

    gc = wd['gate_chunk']
    story = []
    # ------------------------------------------------------------ cover
    story += [P(TITLE, 'h1'),
              P(f'The gatehouse of Derek\'s modular castle as currently approved for the v10 '
                f'64 x 64 starting ward, placed in the Minecraft world: the gate court plot is '
                f'<b>chunk ({gc[0]}, {gc[1]})</b> (blocks {wr("gate_plot")}). Built exactly as '
                f'the kit\'s <b>kit.gatehouse</b> builds it, placed as <b>vision.py</b> places it. '
                f'All coordinates are world X / Y / Z as the F3 screen shows them. Open points are '
                f'on the last page.'),
              Spacer(1, 4), img('iso', max_h=3.2 * inch), Spacer(1, 4)]
    facts = [
        ['Item', 'Value'],
        ['Location', f'Gate chunk ({gc[0]}, {gc[1]}) = the gate court plot, {wr("gate_plot")}. '
                     f'The gatehouse stands on the ward\'s {FIELD} curtain, centred on that chunk, '
                     f'and projects {FIELD} out of it into chunk Z {boxes["gate"]["chunks"][2]}.'],
        ['Assumed (to confirm)', f'Gate faces <b>{wd["facing"]}</b> ({FIELD}); walking level '
                                 f'(passage floor surface) <b>Y {wd["walk_y"]}</b>, so floor / '
                                 f'foundation top blocks at Y {wd["walk_y"] - 1}. One setting each '
                                 f'regenerates the whole guide.'],
        ['Footprint', f'13 x 9 overall: {X_(x0, x1)}, {Z_(tz0, bz1)}. Body 13 x 7 '
                      f'({Z_(bz0, bz1)}); two flanking towers 3 x 3 on the {FIELD} side '
                      f'({X_(tl0, tl1)} and {fx(tr0)}..{fx(tr1)}, {Z_(tz0, bz0)}).'],
        ['Passage', f'3 wide x 4 high: {X_(ax0, ax1)} (centre line {X_(xm)}), {Y_(g, g + 3)}, '
                    f'{FIELD} to {WARD}.'],
        ['Levels', f'Ground floor Y {YW(g)} (floor blocks Y {YW(g - 1)}). Slab {Y_(g + 4, g + 5)}. '
                   f'Upper floor Y {YW(walk)} = the wall walk. Roof deck slab {Y_(g + 10, T)}, '
                   f'deck Y {YW(T + 1)}. Tower walls to Y {YW(TT - 1)}, tower deck Y {YW(TT + 1)}. '
                   f'Highest block Y {YW(TT + 2)} (tower merlons).'],
        ['Reading the pictures', f'The renders are drawn as if seen from outside the gate. Because '
                                 f'Minecraft\'s axes have the other handedness, every picture is '
                                 f'<b>mirrored left-right</b> from what you see standing outside '
                                 f'facing {WARD}. Always trust the coordinates and the compass '
                                 f'words (and the N / E / S / W rose on each picture), never '
                                 f'"left" or "right".'],
        ['Blocks', f'{d["structure_above_g"]:,} above the foundation (fixed) + foundation: 117 on '
                   f'level ground (total {d["level_ground_total"]:,}), more where the ground is '
                   f'lower. Published v10 total {d["published_total"]:,} (checked on the Materials page).'],
    ]
    story.append(table(facts, [1.45 * inch, TEXT_W - 1.45 * inch]))
    story.append(PageBreak())

    # ------------------------------------------------------------ ward -> world: site plan
    story += [P('Ward to world: site plan', 'h2'),
              P(f'The whole v10 ward (vision.py) on the site. Each 16 x 16 plot is exactly one '
                f'chunk (the plot grid starts on chunk edges), so the 4 x 4 ward is chunks X '
                f'{boxes["ward"]["chunks"][0]}..{boxes["ward"]["chunks"][1]}, Z '
                f'{boxes["ward"]["chunks"][2]}..{boxes["ward"]["chunks"][3]}; the curtain and '
                f'towers, centred on the ward\'s outer seams, spill 2 to 4 blocks into the ring of '
                f'chunks round it.', 'small'),
              Spacer(1, 3), img('site', max_h=5.75 * inch), PageBreak()]
    # ------------------------------------------------------------ mapping tables
    mrows = [['Setting', 'Value', 'Source'],
             ['Gate chunk', f'({gc[0]}, {gc[1]}) = X {gc[0] * 16}..{gc[0] * 16 + 15}, '
                            f'Z {gc[1] * 16}..{gc[1] * 16 + 15}', 'Derek'],
             ['Gate faces', f'{wd["facing"]} ({FIELD}): outside the gate is {FIELD}, the ward '
                            f'lies {WARD} of the gatehouse', 'assumption, to confirm'],
             ['Walking level', f'Y {wd["walk_y"]} (floor blocks / foundation top Y '
                               f'{wd["walk_y"] - 1}); every plot, lane and wall walk base is at '
                               f'this level', 'assumption, to confirm'],
             ['Design to world', (f'X = x {wd["dx"]:+d}, Z = z {wd["dz"]:+d}, Y = y {wd["dy"]:+d} '
                                  f'(pure shift, no turn or mirror)' if wd['dx'] is not None else
                                  f'quarter turn to face {wd["facing"]}, Y = y {wd["dy"]:+d}'),
              'derived (design = vision.py)']]
    story += [P('Mapping', 'h2'),
              table(mrows, [1.4 * inch, 6.0 * inch, TEXT_W - 7.4 * inch]), Spacer(1, 6)]
    order = ['ward', 'ring', 'ring_in', 'corner_fl', 'corner_fr', 'corner_bl', 'corner_br',
             'seam_left', 'seam_right', 'seam_back', 'gate', 'gate_body', 'passage', 'gate_plot',
             'gate_usable', 'spill']
    brows = [['Piece', 'X', 'Z', 'Chunks X', 'Chunks Z']]
    for k in order:
        b = boxes[k]
        wb, ch = b['world'], b['chunks']
        brows.append([b['name'], f'{wb[0]}..{wb[1]}' if wb[0] != wb[1] else f'{wb[0]}',
                      f'{wb[2]}..{wb[3]}', f'{ch[0]}..{ch[1]}' if ch[0] != ch[1] else f'{ch[0]}',
                      f'{ch[2]}..{ch[3]}' if ch[2] != ch[3] else f'{ch[2]}'])
    story += [P('Where each piece lands (footprints; corbels and parapets overhang 1 more)', 'h3'),
              table(brows, [3.6 * inch, 1.3 * inch, 1.3 * inch, 1.2 * inch, TEXT_W - 7.4 * inch]),
              Spacer(1, 6)]
    # chunks the walls touch, outside the ward's 16
    wc = {(c[0], c[1]): c[2] for c in d['wall_chunks']}
    wch = boxes['ward']['chunks']
    outside = sorted(k for k in wc if not (wch[0] <= k[0] <= wch[1] and wch[2] <= k[1] <= wch[3]))
    allx = sorted({k[0] for k in wc})
    allz = sorted({k[1] for k in wc})
    ext = wd['extents']
    ex0 = min(e['world'][0] for e in ext.values())
    ex1 = max(e['world'][1] for e in ext.values())
    ez0 = min(e['world'][2] for e in ext.values())
    ez1 = max(e['world'][3] for e in ext.values())

    def side_of(k):
        n = []
        if k[1] < wch[2]:
            n.append('north' if GW.GATE_FACING == 'N' else 'Z-')
        if k[1] > wch[3]:
            n.append('south' if GW.GATE_FACING == 'N' else 'Z+')
        if k[0] < wch[0]:
            n.append('west')
        if k[0] > wch[1]:
            n.append('east')
        return '-'.join(n)
    groups = {}
    for k in outside:
        groups.setdefault(side_of(k), []).append(k)
    gtxt = '; '.join(f'<b>{s}</b>: ' + ', '.join(f'({a}, {b})' for a, b in v)
                     for s, v in groups.items())
    story += [P('Chunks the walls spill into', 'h3'),
              P(f'Curtain, towers and gatehouse together stand in chunks X {allx[0]}..{allx[-1]}, '
                f'Z {allz[0]}..{allz[-1]}: {len(wc)} chunks (the ward\'s edge chunks and the ring of '
                f'chunks round the ward). Every '
                f'block of them, corbels and plinths included, lies inside X {ex0}..{ex1}, '
                f'Z {ez0}..{ez1}. Outside the ward\'s 16 chunks the walls touch {len(outside)} '
                f'chunks: {gtxt}. The gatehouse alone reaches Z {ext["gate"]["world"][2]} '
                f'(tower corbels) in chunk Z {ext["gate"]["chunks"][2]}. Keep these chunks clear '
                f'(and loaded while building).', 'small'),
              PageBreak()]

    # ------------------------------------------------------------ staking
    gb = boxes['gate']['world']
    pb = boxes['passage']['world']
    srows = [['#', 'Stake', 'Corners (X, Z)', 'Y', 'Notes']]

    def srow(n, what, wb, y, note):
        srows.append([str(n), what, corners(wb), y, note])
    srow(1, 'Gate chunk (gate court plot)', boxes['gate_plot']['world'], '-',
         'Chunk edges: F3 "Chunk" shows the chunk; the plot borders (2 wide) are the lanes.')
    srow(2, 'Gatehouse footprint (13 x 9)', gb, f'{YW(g - 1)} top of cobblestone, {YW(g)} floor',
         f'Includes the two flanking towers; the {FIELD} 2 rows ({Z_(tz0, bz0 - 1)}) are built '
         f'only at the tower squares.')
    srow(3, 'Gatehouse body (13 x 7)', boxes['gate_body']['world'], f'{YW(g)}',
         f'{FIELD.capitalize()} wall Z {boxes["gate_body"]["world"][2]}, {WARD} wall Z '
         f'{boxes["gate_body"]["world"][3]}.')
    srows.append(['4', 'Passage centre line', f'X {pb[0] + 1}' if GW.AX_X == 'X' else X_(xm),
                  f'{YW(g)} floor',
                  f'Passage {X_(ax0, ax1)}, from Z {pb[2]} to Z {pb[3]}; carry the line {FIELD} '
                  f'for the approach and {WARD} through the gate court.'])
    srow(5, 'Gate plot usable area (12 x 12)', boxes['gate_usable']['world'], f'{YW(g)}',
         'Buildings of the gate court stay inside this.')
    srows.append(['6', 'Lane spill', f'X {boxes["spill"]["world"][0]}, Z '
                  f'{boxes["spill"]["world"][2]}..{boxes["spill"]["world"][3]}', f'{YW(g)}',
                  f'2 columns of the gatehouse body in the {WEST} lane (open question).'])
    srow(7, 'Ward corners (plot grid)', boxes['ward']['world'], f'{YW(g)}', 'Lanes and plots inside.')
    srow(8, 'Curtain outer (field) faces', boxes['ring']['world'], f'{YW(g)}',
         f'4 thick; inner faces {wr("ring_in")}.')
    n = 9
    for k in ('corner_fl', 'corner_fr', 'corner_bl', 'corner_br'):
        srow(n, boxes[k]['name'], boxes[k]['world'], f'{YW(g)}', '8 x 8, centred on the ring corner.')
        n += 1
    for k in ('seam_left', 'seam_right', 'seam_back'):
        srow(n, boxes[k]['name'], boxes[k]['world'], f'{YW(g)}',
             'Centred on the middle seam of its side.')
        n += 1
    story += [P('Staking out: corners to mark first', 'h2'),
              P(f'Mark these on the ground first (a fence post or wool block on each corner). '
                f'A coordinate is a block: stand on it and F3 "Block" shows that X, Y, Z. Start '
                f'with 1 to 6 for the gatehouse; 7 to 15 lay out the whole ward. Y column: '
                f'the level the stake marks (walking level Y {YW(g)}, foundation top '
                f'Y {YW(g - 1)}).', 'small'), Spacer(1, 3),
              table(srows, [0.35 * inch, 2.15 * inch, 2.35 * inch, 1.3 * inch,
                            TEXT_W - 6.15 * inch]),
              PageBreak()]

    # ------------------------------------------------------------ materials
    names = list(d['total'].keys())
    rows = [['Block'] + [f'S{n}' for n in range(1, 8)] + ['Total', 'Stacks of 64']]
    for nm in names:
        r = [NICE.get(nm, nm)]
        for s in range(1, 8):
            v = stg[s]['blocks'].get(nm, 0)
            r.append(str(v) if v else '-')
        r += [f'{d["total"][nm]:,}', stacks(d['total'][nm])]
        rows.append(r)
    tot = [stg[s]['total'] for s in range(1, 8)]
    rows.append(['<b>Total</b>'] + [f'<b>{t:,}</b>' for t in tot] +
                [f'<b>{d["grand_total"]:,}</b>', ''])
    # consistency: the structure above the floor is vision.py's, block for block
    for nm in names:
        s_sum = sum(stg[s]['blocks'].get(nm, 0) for s in range(1, 8))
        assert s_sum == d['total'][nm], nm
        v_struct = vis['blocks'].get(nm, 0) - (vis['foundation'] if nm == 'cobblestone' else 0)
        g_struct = d['total'][nm] - (d['foundation'] if nm == 'cobblestone' else 0)
        assert v_struct == g_struct, nm
    assert vis['structure_identical']
    assert d['structure_above_g'] + vis['foundation'] == vis['total'] == d['published_total']
    assert sum(tot) == d['grand_total'] == d['level_ground_total']
    cw = [2.3 * inch] + [0.62 * inch] * 7 + [1.1 * inch, 1.4 * inch]
    story += [P('Materials', 'h2'),
              P(f'Counted block by block from the built world (terrain excluded), for <b>level '
                f'ground</b>: the foundation (S1) is one layer of 117 cobblestone at Y {YW(g - 1)}. '
                f'Where the ground is lower, add one cobblestone per column for every block it '
                f'drops below Y {YW(g - 1)} (stage 1). Columns S1..S7 are the build stages on the '
                f'following pages.'),
              Spacer(1, 4), table(rows, cw, bold_last=True), Spacer(1, 8),
              P(f'Check against the published {d["published_total"]:,}', 'h3'),
              P(f'Everything from the base course up (stages 2 to 7) is <b>{d["structure_above_g"]:,} '
                f'blocks</b>, block-for-block identical in this guide\'s build and in vision.py\'s '
                f'v10 ward (checked by rebuilding the ward). Only the foundation (stage 1, '
                f'cobblestone) depends on the ground. The published figure was counted on the '
                f'design\'s hill, where the gate plot\'s pad already filled under the back rows:'),
              table([['Foundation case', 'Foundation', 'Total'],
                     [f'<b>Real site, level ground</b>: the ground top is already at Y {YW(g - 1)} '
                      f'under all 117 columns', '117', f'<b>{d["level_ground_total"]:,}</b>'],
                     [f'Real site, lower ground: every column filled from solid ground up to '
                      f'Y {YW(g - 1)}', f'117 + 1 per block of drop per column', 'more'],
                     [f'Published v10 figure: design hill, gate plot pad already under the back '
                      f'rows ({vis["pads_under"]} cells of pad and lane at the foundation level '
                      f'count to the plot, not the gatehouse)', f'{vis["foundation"]}',
                      f'{vis["total"]:,}'],
                     [f'Design hill, built before the pad (ground {d["hill_terrain"]["min"] + GW.DY}'
                      f'..{d["hill_terrain"]["max"] + GW.DY} in world Y under the footprint)',
                      f'{d["hill_foundation"]}', f'{d["structure_above_g"] + d["hill_foundation"]:,}']],
                    [6.6 * inch, 1.9 * inch, TEXT_W - 8.5 * inch]),
              Spacer(1, 4),
              P(f'So {d["published_total"]:,} - {d["level_ground_total"]:,} = '
                f'{d["published_total"] - d["level_ground_total"]} is foundation cobblestone '
                f'only, needed on the design hill and not on level ground.', 'small'),
              P('Stone-brick mix: the kit weathers the body by a fixed hash of each position '
                '(about 70 % plain, 18 % cracked, 12 % mossy). Any similar random mix is fine; '
                f'the three together are {sum(d["total"].get(k, 0) for k in ("stone_bricks", "cracked_stone_bricks", "mossy_stone_bricks")):,} blocks.',
                'small'),
              PageBreak()]

    # ------------------------------------------------------------ stages
    S = {}
    S[1] = dict(plans=['plan_y08'], steps=[
        f'Stake the footprint (staking list, rows 2 and 3): 13 x 9 blocks, {X_(x0, x1)}, '
        f'{Z_(tz0, bz1)}. The {FIELD} 2 rows ({Z_(tz0, bz0 - 1)}) are only built at the '
        f'two tower squares later; the strip between them ({X_(tl1 + 1, tr0 - 1)}) is the landing '
        f'in front of the gate.',
        f'Fill every one of the gatehouse\'s <b>117 columns</b> with <b>cobblestone</b> from solid '
        f'ground up to and including <b>Y {YW(g - 1)}</b>. Clear everything above it to air: '
        f'Y {YW(g)} and up must be empty over the whole footprint (dig away any higher ground, '
        f'trees, grass).',
        f'Count: <b>117</b> on level ground (ground top already at Y {YW(g - 1)}: one layer). '
        f'Where the ground is lower, each column needs one more cobblestone for every block it '
        f'drops (e.g. ground at Y {YW(g - 3)} under the whole footprint: 3 layers = 351). Fill '
        f'soft ground (sand, gravel, water) out down to something solid.',
        'The top of this pad is the floor of the passage and of the ground floor; the kit '
        'puts no other floor there.',
        f'The curtain on both sides (up to {X_(x0 - 1)} and from {fx(x1 + 1)}, '
        f'{Z_(d["cell"][1], d["cell"][1] + 3)}) and the corner and seam towers have their own '
        f'cobblestone plinths (same rule: up to Y {YW(g - 1)}, with batter steps where the '
        f'ground is deep); drawn for context only and not in this bill.'])
    S[2] = dict(plans=['plan_y09', 'plan_y10', 'plan_y12'], steps=[
        f'<b>Base course, Y {YW(g)}</b>: one ring of <b>cobblestone</b> round the body '
        f'({X_(x0, x1)}, {Z_(bz0, bz1)}) and round each tower ({X_(tl0, tl1)} / '
        f'{fx(tr0)}..{fx(tr1)}, {Z_(tz0, bz0)}). Leave the passage {X_(ax0, ax1)} open in the '
        f'{FIELD} wall ({Z_(bz0)}) and the {WARD} wall ({Z_(bz1)}), and leave the middle of '
        f'each tower empty: a 1 x 1 shaft at {XZ(tl0 + 1, tz0 + 1)} and {XZ(tr0 + 1, tz0 + 1)}. '
        f'40 cobblestone.',
        f'<b>Walls, {Y_(g + 1, g + 3)}</b> (3 rows): the same rings in <b>stone bricks</b> '
        f'(mixed plain / cracked / mossy). The inside of the body stays one open space, '
        f'{X_(x0 + 1, x1 - 1)}, {Z_(bz0 + 1, bz1 - 1)}, with the passage running straight '
        f'through it.',
        f'<b>Arrow slits</b>: in each tower leave two blocks of air in rows {Y_(g + 1, g + 2)}: '
        f'one in the {FIELD} face ({XZ(tl0 + 1, tz0)} and {XZ(tr0 + 1, tz0)}) and one in the '
        f'outer side face ({WEST} tower {XZ(tl0, tz0 + 1)}, {EAST} tower {XZ(tr1, tz0 + 1)}).',
        f'<b>Arch, on both faces</b> ({FIELD} {Z_(bz0)}, {WARD} {Z_(bz1)}): <b>polished '
        f'diorite</b> jambs at {X_(ax0 - 1)} and {fx(ax1 + 1)}, rows {Y_(g + 1, g + 4)}; head '
        f'row Y {YW(g + 4)}: polished diorite at {X_(ax0)} and {fx(ax1)} with a <b>chiseled stone '
        f'brick</b> keystone at {X_(xm)}; a polished diorite tip at {X_(xm)}, Y {YW(g + 5)}. '
        f'(11 diorite + 1 keystone per face; the head and tip sit in the slab rows, set them now.)',
        f'<b>Springers</b> (accent B): on each face, one <b>deepslate brick stair</b> upside down '
        f'at {X_(ax0)}, Y {YW(g + 3)} (back to the {WEST}) and one at {X_(ax1)}, Y {YW(g + 3)} '
        f'(back to the {EAST}), with one <b>iron bar</b> between them at {X_(xm)}. 4 stairs, '
        f'2 bars. The passage is then 3 wide and 4 high ({Y_(g, g + 3)}).'])
    S[3] = dict(plans=['plan_y13'], steps=[
        f'<b>Slab rows Y {YW(g + 4)} and Y {YW(g + 5)}</b>: fill the whole body solid, 13 x 7 '
        f'({X_(x0, x1)}, {Z_(bz0, bz1)}), in stone bricks, round the arch blocks already placed. '
        f'This is the passage ceiling and the upper floor (2 thick, as every floor in the kit).',
        'Keep the towers rising as rings with the 1 x 1 shaft open (no slits in these rows).',
        'The kit leaves no hatch, stair or ladder through this slab: the upper floor is reached '
        'only from the wall walk (see the open questions).'])
    S[4] = dict(plans=['plan_y15', 'plan_y16'], steps=[
        f'<b>Walls {Y_(walk, walk + 3)}</b> (4 rows, the upper storey\'s clear height) on the body '
        f'ring; the upper floor is one room, inside {X_(x0 + 1, x1 - 1)}, {Z_(bz0 + 1, bz1 - 1)} '
        f'(11 x 5), walking on the slab at Y {YW(walk)}.',
        f'<b>Wall-walk doors</b>: in both side walls leave an opening 2 wide and 3 high at '
        f'{Z_(wz0, wz1)}, {Y_(walk, walk + 2)}: in the {WEST} wall ({X_(x0)}) and the {EAST} wall '
        f'({X_(x1)}). They line up with the curtain\'s 2-wide walk ({Z_(wz0, wz1)}, walking '
        f'surface Y {YW(walk)}), so the walk runs straight through the upper floor.',
        f'<b>Windows</b>: <b>glass panes</b> at {X_(xm - 2)} and {fx(xm + 2)}, rows '
        f'{Y_(walk + 1, walk + 2)}, in the {FIELD} wall ({Z_(bz0)}) and in the {WARD} wall '
        f'({Z_(bz1)}). 8 panes.',
        f'<b>Towers</b>: keep rising; second pair of slits at rows {Y_(walk + 1, walk + 2)}, same '
        f'places as on the ground storey.'])
    S[5] = dict(plans=['plan_y20', 'plan_y21', 'plan_y22'], steps=[
        f'<b>Roof deck slab, Y {YW(g + 10)} and Y {YW(T)}</b>: fill the body solid, 13 x 7. '
        f'Y {YW(T)} is the top wall row. Towers keep rising as rings.',
        f'<b>Machicolation corbels, Y {YW(T)}</b> (accent A): a ring of <b>polished diorite '
        f'stairs, upside down</b>, one block outside the body ({X_(x0 - 1, x1 + 1)} along '
        f'{Z_(bz0 - 1)} and {Z_(bz1 + 1)}; {Z_(bz0, bz1)} along {X_(x0 - 1)} and {X_(x1 + 1)}), '
        f'back of each stair against the wall. Skip the cells the towers already fill. 40 stairs '
        f'in the kit, of which 2 land inside the tower shafts (hidden; see open questions).',
        f'<b>Parapet, Y {YW(T + 1)}</b>: stone bricks on that same ring ({X_(x0 - 1, x1 + 1)}, '
        f'{Z_(bz0 - 1, bz1 + 1)}), wherever it is still empty.',
        f'<b>Merlons, Y {YW(T + 2)}</b>: on the ring, every other block (the kit uses the blocks '
        f'where X + Z is '
        f'{"even" if (GW.xz(0, 0)[0] + GW.xz(0, 0)[1]) % 2 == 0 else "odd"}) and always on the 4 '
        f'corners.',
        f'Tower walls reach Y {YW(T + 2)} in this stage; the third pair of slits is at rows '
        f'{Y_(T + 2, T + 3)} (Y {YW(T + 2)} here, Y {YW(T + 3)} in stage 6).',
        f'Once the roof is on (stage 7) the only open deck is a 1-wide strip on top of the '
        f'{FIELD} wall: {Z_(bz0)}, {X_(tl1 + 1, tr0 - 1)}, at Y {YW(T + 1)}, behind the parapet.'])
    S[6] = dict(plans=['plan_y26', 'plan_y27'], steps=[
        f'<b>Tower walls {Y_(T + 3, TT - 1)}</b>: carry both 3 x 3 rings up, shaft still open, '
        f'slits at Y {YW(T + 3)} (the top of the third pair).',
        f'<b>Tower deck, Y {YW(TT)}</b>: fill each tower solid 3 x 3, closing the shaft.',
        f'<b>Tower corbels, Y {YW(TT)}</b> (accent A): polished diorite stairs upside down, one out '
        f'round each tower: a 5 x 5 ring ({X_(tl0 - 1, tl1 + 1)} and {fx(tr0 - 1)}..{fx(tr1 + 1)}, '
        f'{Z_(tz0 - 1, bz0 + 1)}). 16 per tower, 32 in all.',
        f'<b>Tower parapet, Y {YW(TT + 1)}</b>: stone bricks on the 5 x 5 ring; the 3 x 3 inside '
        f'is the tower deck. <b>Merlons, Y {YW(TT + 2)}</b>: every other block, corners solid.',
        'There is no stair, ladder or door to the tower decks in the kit (open question).'])
    S[7] = dict(plans=[], steps=[
        f'<b>Hipped slate roof</b>, inside the body parapet: ring 1 at Y {YW(T + 1)}: <b>deepslate '
        f'tile stairs</b> on the rim of {X_(x0, x1)}, {Z_(bz0 + 1, bz1)}, each stair\'s back to '
        f'the middle (34 stairs). Ring 2 at Y {YW(T + 2)}: {X_(x0 + 1, x1 - 1)}, '
        f'{Z_(bz0 + 2, bz1 - 1)} (26 stairs). Cap at Y {YW(T + 3)}: <b>deepslate tiles</b> over '
        f'{X_(x0 + 2, x1 - 2)}, {Z_(bz0 + 3, bz1 - 2)} (9 x 2 = 18). The roof is hollow underneath.',
        f'<b>Portcullis</b> (shown raised): <b>iron bars</b> at {X_(ax0, ax1)}, Y {YW(g + 3)}, '
        f'{Z_(bz0 + 1)}, just inside the {FIELD} arch. 3 bars. The kit gives no mechanism and no '
        f'lowered position.',
        f'<b>Banners</b>: a <b>red banner</b> on each face over the gate, {X_(xm)}, Y {YW(g + 9)}: '
        f'on the {FIELD} wall at {Z_(bz0 - 1)} and on the {WARD} wall at {Z_(bz1 + 1)}.',
        f'<b>Torches</b>: wall torches beside both arches at Y {YW(g + 2)}: {X_(ax0 - 1)} and '
        f'{fx(ax1 + 1)}, in front of the {FIELD} face ({Z_(bz0 - 1)}) and the {WARD} face '
        f'({Z_(bz1 + 1)}).'])
    for s in range(1, 8):
        st = stg[s]
        cnt = dict(st['blocks'])
        tot_s = st['total']
        mat = ', '.join(f'{v} {NICE.get(k, k).lower()}' for k, v in cnt.items())
        if s == 1:
            mat += ' on level ground; 1 more per column for every block the ground is lower'
        head = [P(f'Stage {s}: {st["name"]}', 'h2'),
                P(f'<b>Blocks in this stage ({tot_s:,}):</b> {mat}.', 'small'), Spacer(1, 4),
                img(f'stage{s}', max_h=3.5 * inch)]
        story.append(KeepTogether(head))
        story += [P('Steps', 'h3'), steps(S[s]['steps'])]
        pls = S[s]['plans']
        for i in range(0, len(pls), 2):
            story.append(PageBreak())
            story.append(P(f'Stage {s}: layer plans' + (' (continued)' if i else '') +
                           f' (one layer each; world {GW.AX_X} / {GW.AX_Z} on the rulers, '
                           f'{FIELD} at the bottom, mirrored: go by the numbers)', 'h3'))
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
    lx = lambda v: fx(d['cell'][0] + v)          # noqa: E731  catalog local x -> world
    oq = [
        f'<b>Y level and gate direction are assumptions pending Derek\'s confirmation.</b> This '
        f'guide assumes the gate faces <b>{wd["facing"]}</b> and the walking level (passage '
        f'floor surface) is <b>Y {wd["walk_y"]}</b> (foundation top Y {wd["walk_y"] - 1}). The gate '
        f'chunk ({gc[0]}, {gc[1]}) is Derek\'s. If either assumption changes, the whole guide is '
        f'regenerated with one command; every coordinate here changes with it.',
        f'<b>Interior fit-out not chosen.</b> The kit shell is two empty rooms: the ground floor '
        f'is one open space with the passage running through it (no partitions, no doors), the '
        f'upper floor one 11 x 5 room. The interiors thread proposed a fit-out '
        f'(interiors_modules.gatehouse: gatekeeper\'s room on the {WEST} side, guardroom on the '
        f'{EAST} side, partitions at X {lx(5)} and {lx(9)} with doors, an armory upstairs from '
        f'rooms.gatehouse_armory), but it is not in the v10 vision build or its 1,457 count. '
        f'Decide whether to use it.',
        f'<b>No way between the floors.</b> No stair, ladder or hatch joins the ground floor and '
        f'the upper floor; the upper floor is reached only from the wall walk. (The interiors '
        f'proposal adds a ladder at {XZ(d["cell"][0] + 11, d["cell"][1] + 4)} through a 1 x 1 '
        f'hatch.)',
        f'<b>No way onto the roof deck or the tower tops.</b> The deck slab is solid, the towers '
        f'are sealed 1 x 1 hollow shafts with no door, and nothing leads to the tower decks '
        f'(Y {YW(TT + 1)}). The tower slits look into an empty shaft.',
        f'<b>The "roof deck" is mostly roof.</b> The hipped roof covers almost the whole deck; '
        f'what stays walkable is a 7 x 1 strip on the {FIELD} wall ({Z_(bz0)}, '
        f'{X_(tl1 + 1, tr0 - 1)}). The catalog\'s "roof deck walks at g+12" overstates it.',
        '<b>Portcullis mechanism undefined.</b> The kit only shows a raised row of iron bars; there '
        'is no lowered state, mechanism (pistons, doors, fence gates) or gate leaf. As built the '
        'passage cannot be closed.',
        f'<b>Ground-floor surface undefined.</b> The kit puts no floor at Y {YW(g - 1)}; the '
        f'foundation top is the floor. In vision.py\'s ward the gate plot\'s lane gravel shows '
        f'through inside the gatehouse ({Z_(bz0 + 3, bz0 + 4)}, and {X_(x0)} at '
        f'{Z_(bz1 - 1, bz1)}).',
        f'<b>Foundation on the real site.</b> 117 on level ground, more where the ground is lower '
        f'(see stage 1); the published 1,457 counted the design hill. No batter is specified for '
        f'the gatehouse plinth (the curtain has one), and the approach on the {FIELD} side of the '
        f'gate (ramp, any ditch or bridge, the landing in front at {X_(tl1 + 1, tr0 - 1)}) is '
        f'outside this guide.',
        f'<b>Lane spill.</b> The 13-wide body puts 2 columns ({X_(x0)}, {Z_(bz1 - 1, bz1)}) into '
        f'the gate plot\'s {WEST} lane. Known since v8; a 12-wide body would fix it; not decided.',
        f'<b>"13 x 9" vs "13 x 7".</b> Not a real conflict: the body is 13 x 7 ({Z_(bz0, bz1)}) in '
        f'the code and in the catalog\'s module table; 13 x 9 is the whole footprint with the '
        f'towers ({Z_(tz0, bz1)}), which the materials PDF calls "Body 13 x 9". Suggest wording '
        f'both as "footprint 13 x 9, body 13 x 7".',
        f'<b>Hidden corbels.</b> The kit\'s body corbel ring also puts one polished diorite stair '
        f'inside each tower shaft at Y {YW(T)} ({XZ(tl0 + 1, tz0 + 1)} / {XZ(tr0 + 1, tz0 + 1)}). '
        f'They are counted in the 1,457 but cannot be seen; a builder can skip them (2 blocks).',
        f'<b>Walk step {EAST} of the gatehouse (hill version only).</b> The hill thread\'s layout '
        f'steps the {FIELD} walk +3 at {X_(72)}, just {EAST} of the gatehouse (a 2-wide stair on '
        f'the walk). The v10 vision keeps the walk level at Y {YW(walk)}; this guide follows v10.',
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
                            author='modular-castle',
                            subject=f'Gatehouse build guide, world coordinates ({GW.summary()})')
    doc.build(build(d), onFirstPage=footer, onLaterPages=footer)
    print('wrote', PDF)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        shutil.copy(PDF, os.path.join(out_dir, os.path.basename(PDF)))
        for name in sorted(os.listdir(OUT)):
            if name.startswith('gatehouse_guide_') and name.endswith('.png') or \
                    name == 'gatehouse_guide_bom.md':
                shutil.copy(os.path.join(OUT, name), out_dir)
        print('copied to', out_dir)


if __name__ == '__main__':
    main()
