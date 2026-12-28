"""Cliff dock variant: JÄRNGÅRD in block letters inlaid in the cliff face.

    python -m blockrender scenes/greymantle/cliff-dock/cliff_dock_lettering.py

    out/cliff_dock_lettering_front.png    front elevation from the water, with rulers (in-game Y)
    out/cliff_dock_lettering_iso.png      iso from the water side (front-left)
    out/cliff_dock_lettering_closeup.png  close-up front view of the lettered wall

The dock is dock.py's build() unchanged except for the cliff context, which runs
further east (CLIFF_X1) so the word fits on the clear face east of the foot
tunnel. The letters replace the face blocks (z = 0): inlaid flush, not proud.
Font: lettering.py (4-high capitals, diacritics in a 2-row band above).

Source tags: USER stated by the user, COUNT derived, ESTIMATE a design guess.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import dock as D                                  # noqa: E402
import lettering as LT                            # noqa: E402
from blockrender import render, iso, ortho, L, Style   # noqa: E402

WORD = 'JÄRNGÅRD'          # USER: "make it say Järngård" (set in capitals)
LETTER_BLOCK = 'polished_blackstone'   # ESTIMATE: dark, flat, reads on light stone
PANEL_BLOCK = 'stone'      # ESTIMATE: the face behind the word, made flat (no recesses,
                           # no andesite / cobble mottling, soil rows dressed in stone)
CLIFF_X1 = 58              # ESTIMATE: cliff context extended east from 51 so the word fits
                           # (the user calls the real wall "really large")
WALL_X0 = D.FOOT_X + D.FOOT_LEN       # COUNT: first clear face column east of the foot tunnel = 23
WALL_X1 = CLIFF_X1                    # COUNT: last face column
PANEL_Y0 = D.DECK_TOP                 # COUNT: first face row above the deck blocks = 64
PANEL_Y1 = D.TOP - 1                  # COUNT: top face row (the old grass row) = 69
LETTER_Y0 = PANEL_Y0                  # COUNT: caps sit on the deck walking level (no bottom margin)
WORD_W = LT.width(WORD)               # COUNT: 32 with 4-wide N and 1-block gaps
WORD_X0 = WALL_X0 + (WALL_X1 - WALL_X0 + 1 - WORD_W) // 2   # COUNT: centred on the clear face
WORD_X1 = WORD_X0 + WORD_W - 1
MARK_Y = LETTER_Y0 + LT.CAP_H + LT.ACCENT_H - 1   # COUNT: top diacritic row = 69 (top face row)

OUT = 'out'
LABEL_SIZE = 24            # ESTIMATE (view only): label font px
SC_FRONT, SC_ISO, SC_CLOSE = 26, 24, 64   # ESTIMATE (view only): px per block
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)


def build():
    old_x1, D.CLIFF_X1 = D.CLIFF_X1, CLIFF_X1     # dock.build() reads the module constant
    try:
        w, info = D.build()
    finally:
        D.CLIFF_X1 = old_x1
    assert PANEL_Y1 - PANEL_Y0 + 1 >= LT.CAP_H + LT.ACCENT_H, 'cliff too low for the lettering'
    assert WORD_X0 - WALL_X0 >= 1 and WALL_X1 - WORD_X1 >= 1, 'no side margin'
    # flat panel: face plane z = 0 over the clear stretch, recessed cells filled
    for x in range(WALL_X0, WALL_X1 + 1):
        for y in range(PANEL_Y0, PANEL_Y1 + 1):
            w.put(x, y, 0, PANEL_BLOCK)
    n = 0
    for x, y, _kind in LT.cells(WORD, WORD_X0, LETTER_Y0):
        w.put(x, y, 0, LETTER_BLOCK)
        n += 1
    info.update(count=len(w.blocks), letter_blocks=n)
    return w, info


w, info = build()
WS, TOP, DT = D.WATER_SURFACE, D.TOP, D.DECK_TOP
spans = LT.letter_spans(WORD, WORD_X0)
sp = {i: s for i, s in enumerate(spans)}
a_x = sp[1][1] + 1                      # Ä centre column
aa_x = sp[5][1] + 1                     # Å centre column
mid_x = (WORD_X0 + WORD_X1) / 2 + 0.5
sub = (f'"{WORD}" (USER) inlaid flush in the cliff face: {LT.CAP_H}-high capitals, umlaut dots in the '
       f"top row, ring closing on the A's apex, " f'{info["letter_blocks"]} {LETTER_BLOCK.replace("_", " ")} blocks on a flat '
       f'{PANEL_BLOCK} panel x {WALL_X0}..{WALL_X1}, y {PANEL_Y0}..{PANEL_Y1}; cliff {D.CLIFF_HEIGHT} high (USER)')


def word_labels(close=False):
    out = [
        L(f'Umlaut on Ä: two blocks, y={MARK_Y}', (a_x + 0.5, MARK_Y + 1, 0), 'left'),
        L(f'Ring on Å: diamond closing on the apex, y={MARK_Y - 1}..{MARK_Y}', (aa_x + 0.5, MARK_Y + 1, 0), 'right'),
        L(f'Capitals {LT.CAP_H} high, y={LETTER_Y0}..{LETTER_Y0 + LT.CAP_H - 1}', (sp[0][2] + 0.5, LETTER_Y0 + 2.5, 0), 'left'),
        L(f'{LETTER_BLOCK.replace("_", " ").capitalize()}, inlaid flush (z=0)', (sp[7][2] + 0.5, LETTER_Y0 + 1.5, 0), 'right'),
        L(f'Flat {PANEL_BLOCK} panel, {WALL_X1 - WALL_X0 + 1} x {PANEL_Y1 - PANEL_Y0 + 1}', (WALL_X1 + 0.5, PANEL_Y0 + 4.5, 0), 'right'),
    ]
    if close:
        out += [
            L(f'Deck walking level y={DT}', (WALL_X0 + 0.5, DT, -1), 'left'),
            L(f'Word {WORD_W} wide, x {WORD_X0}..{WORD_X1}', (sp[3][1] + 1, LETTER_Y0, 0), 'left'),
        ]
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    yfmt = lambda y: f'y{y}'      # noqa: E731  design y == in-game y
    render(w, ortho('front'), f'{OUT}/cliff_dock_lettering_front.png', scale=SC_FRONT, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           title=f'Cliff dock with {WORD} on the cliff face: front elevation from the water', note=sub,
           labels=[
               L(f'Cliff {D.CLIFF_HEIGHT} high (USER): water y={WS} to clifftop y={TOP}', (-6, TOP - 3, 0), 'left'),
               L('Boathouse and hoist', (3, TOP + 3, D.BH_Z0), 'left'),
               L('Stairway and foot tunnel', (D.FOOT_X + 1, WS + 2, 0), 'left'),
           ] + [lb for lb in word_labels() if not lb.text.startswith('Capitals')])
    render(w, iso('front-left', yaw=35), f'{OUT}/cliff_dock_lettering_iso.png', scale=SC_ISO, style=style,
           title=f'Cliff dock with {WORD} on the cliff face: from the water', note=sub,
           labels=[
               L('Boathouse and hoist', (3, TOP + 6, D.BH_Z0 + 1), 'left'),
               L(f'Cliff face, {D.CLIFF_HEIGHT} blocks above the water (USER)', (-6, TOP - 2, 0), 'left'),
               L(f'{WORD}: {LT.CAP_H}-high inlaid capitals', (mid_x, LETTER_Y0 + 2, 0), 'right'),
               L(f'Ring on Å and dots on Ä in the top row', (aa_x + 0.5, MARK_Y + 1, 0), 'right'),
           ])
    render(w, ortho('front'), f'{OUT}/cliff_dock_lettering_closeup.png', scale=SC_CLOSE, ruler=True, grid=True,
           ruler_vfmt=yfmt, ruler_vtitle='in-game Y', style=style,
           clip={'x': (WALL_X0 - 2, WALL_X1), 'y': (WS - 1, TOP - 1), 'z': (-D.WALK_W, None)},
           title=f'The lettered wall, close up: {WORD}', note=sub, labels=word_labels(close=True))


if __name__ == '__main__':
    main()
