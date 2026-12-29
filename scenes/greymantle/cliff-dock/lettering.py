"""Block lettering: a tiny procedural capital font for inlaying words into a wall.

Glyphs are 4 rows high (cap height) and 3 or 4 columns wide, drawn as strings
top row first, 'X' = block. Diacritics sit in a separate 2-row band ABOVE the
cap height: one empty row, then the mark row. So a full line is
CAP_H + ACCENT_H = 6 rows, which is what a 7-high cliff leaves above a dock.

    Ä  two dots (X.X) in the top row, one empty row between them and the A
    Å  the ring: a 3 x 3 diamond whose bottom block is the A's apex, so the
       ring has a visible hole and does not read as a dot

The word is laid out left to right along +x on a face plane (z fixed), the
glyph's bottom row at y0. Nothing here knows about the dock.
"""

CAP_H = 4          # ESTIMATE: cap height in blocks
ACCENT_H = 2       # ESTIMATE: gap row + mark row above the caps
GAP = 1            # ESTIMATE: empty columns between letters

GLYPHS = {
    'J': ("..X",
          "..X",
          "X.X",
          "XXX"),
    'A': (".X.",
          "X.X",
          "XXX",
          "X.X"),
    'R': ("XX.",
          "X.X",
          "XX.",
          "X.X"),
    'N': ("X..X",
          "XX.X",
          "X.XX",
          "X..X"),
    'G': ("XXX",
          "X..",
          "X.X",
          "XXX"),
    'D': ("XX.",
          "X.X",
          "X.X",
          "XX."),
}

# marks: ACCENT_H rows (top first, same width as the base glyph) above the caps.
# Ä keeps the row next to the caps empty; Å's ring is a diamond that closes on
# the A's apex, so it reads as a ring with a hole rather than a dot.
ACCENTS = {
    'Ä': ('A', ("X.X",
                "...")),
    'Å': ('A', (".X.",
                "X.X")),
}


def glyph(ch):
    """(rows, mark) for a character; rows top first, mark is a tuple of rows or None."""
    ch = ch.upper()                      # 'ä'.upper() == 'Ä'
    if ch in ACCENTS:
        base, mark = ACCENTS[ch]
        return GLYPHS[base], mark
    return GLYPHS[ch], None


def width(text, gap=GAP):
    """Total width in blocks of `text` set with `gap` columns between letters."""
    ws = [len(glyph(ch)[0][0]) for ch in text]
    return sum(ws) + gap * (len(ws) - 1)


def cells(text, x0, y0, gap=GAP):
    """Yield (x, y, kind) for every block of `text`; kind is 'letter' or 'mark'.

    x0: left column of the first letter; y0: bottom row of the caps.
    Marks fill rows y0 + CAP_H .. y0 + CAP_H + ACCENT_H - 1 (top row first).
    """
    x = x0
    for ch in text:
        rows, mark = glyph(ch)
        w = len(rows[0])
        for r, row in enumerate(rows):
            y = y0 + CAP_H - 1 - r
            for i, cch in enumerate(row):
                if cch == 'X':
                    yield x + i, y, 'letter'
        if mark:
            for r, row in enumerate(mark):
                y = y0 + CAP_H + ACCENT_H - 1 - r
                for i, cch in enumerate(row):
                    if cch == 'X':
                        yield x + i, y, 'mark'
        x += w + gap


def letter_spans(text, x0, gap=GAP):
    """[(ch, x_left, x_right)] for each letter, for labels."""
    out, x = [], x0
    for ch in text:
        w = len(glyph(ch)[0][0])
        out.append((ch, x, x + w - 1))
        x += w + gap
    return out
