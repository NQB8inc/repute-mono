"""The characters that are built by rule, not drawn: box drawing, blocks, shades and braille.

They fill the whole line (from BOTTOM to TOP), so that at a line height of 1.32 a box closes and a column of blocks
has no seams.
"""
from glyphs import BOTTOM, GLYPHS, MID, TOP, W, C
from shapes import K, Shape, blob, rect, ring, stroke

H = TOP - BOTTOM


def tiles(boxes):
    """Rectangles that don't overlap, kept as they are."""
    s = Shape()
    pen = s.path.getPen()
    for x0, y0, x1, y1 in boxes:
        pen.moveTo((x0, y0))
        pen.lineTo((x1, y0))
        pen.lineTo((x1, y1))
        pen.lineTo((x0, y1))
        pen.closePath()
    return s


# --- Box drawing --------------------------------------------------------------------------------------------------
# Each character is its four arms, in the order up, right, down, left: 0 none, 1 light, 2 heavy, 3 double.

LINES = {
    0x2500: "0101 0202 1010 2020",
    0x250C: "0110 0210 0120 0220 0011 0012 0021 0022 1100 1200 2100 2200 1001 1002 2001 2002",
    0x251C: "1110 1210 2110 1120 2120 2210 1220 2220 1011 1012 2011 1021 2021 2012 1022 2022",
    0x252C: "0111 0112 0211 0212 0121 0122 0221 0222 1101 1102 1201 1202 2101 2102 2201 2202",
    0x253C: "1111 1112 1211 1212 2111 1121 2121 2112 2211 1122 1221 2212 1222 2122 2221 2222",
    0x2550: "0303 3030 0310 0130 0330 0013 0031 0033 1300 3100 3300 1003 3001 3003 1310 3130 3330 1013 3031 3033 "
            "0313 0131 0333 1303 3101 3303 1313 3131 3333",
    0x2574: "0001 1000 0100 0010 0002 2000 0200 0020 0201 1020 0102 2010",
}
# Where each arm ends: its direction, as (dx, dy).
WAYS = ((0, 1), (1, 0), (0, -1), (-1, 0))


def _arm(way, half, back):
    """A bar from the centre to the edge of the cell, `half` thick each side, starting `back` behind the centre."""
    dx, dy = WAYS[way]
    if dx:
        x0, x1 = (C - back, W) if dx > 0 else (0, C + back)
        return rect(x0, MID - half, x1, MID + half)
    y0, y1 = (MID - back, TOP) if dy > 0 else (BOTTOM, MID + back)
    return rect(C - half, y0, C + half, y1)


def lines(arms):
    arms = [int(a) for a in arms]

    def draw(g):
        u = g.u
        thick = {0: 0, 1: u, 2: 2 * u, 3: 3 * u}
        solid, hollow, single = Shape(), Shape(), Shape()
        for way, kind in enumerate(arms):
            if not kind:
                continue
            sides = [arms[(way + 1) % 4], arms[(way + 3) % 4]]
            across = arms[(way + 2) % 4]
            doubles = sides.count(3)
            if kind == 3:
                # The space between the two lines starts where the line across the end stops, if there is one.
                closing = u if doubles else max(thick[s] for s in sides)
                back = 1.5 * u if doubles else closing / 2
                solid += _arm(way, 1.5 * u, back)
                hollow += _arm(way, 0.5 * u, back - closing)
            else:
                if doubles == 2:  # meets a double line: stop at its near side, unless the line carries on through
                    back = 0 if across in (1, 2) else -0.5 * u
                elif doubles == 1:  # the corner of a double line: reach its far side
                    back = 1.5 * u
                else:
                    back = max(thick[s] for s in sides) / 2
                single += _arm(way, thick[kind] / 2, back)
        return (solid - hollow) + single
    return draw


for start, row in LINES.items():
    for i, arms in enumerate(row.split()):
        GLYPHS[chr(start + i)] = lines(arms)


def dashes(count, upright, heavy):
    def draw(g):
        half = g.u * (2 if heavy else 1) / 2
        step = (H if upright else W) / count
        gap = step * 0.2
        out = []
        for i in range(count):
            a, b = i * step + gap, (i + 1) * step - gap
            out.append((C - half, BOTTOM + a, C + half, BOTTOM + b) if upright else (a, MID - half, b, MID + half))
        return tiles(out)
    return draw


for code, (count, upright, heavy) in {
    0x2504: (3, 0, 0), 0x2505: (3, 0, 1), 0x2506: (3, 1, 0), 0x2507: (3, 1, 1),
    0x2508: (4, 0, 0), 0x2509: (4, 0, 1), 0x250A: (4, 1, 0), 0x250B: (4, 1, 1),
    0x254C: (2, 0, 0), 0x254D: (2, 0, 1), 0x254E: (2, 1, 0), 0x254F: (2, 1, 1),
}.items():
    GLYPHS[chr(code)] = dashes(count, upright, heavy)


def corner(right, up):
    """A rounded corner: a quarter circle that leaves the cell to the right or left, and up or down."""
    def draw(g):
        u, r = g.u, 190
        sx, sy = (1 if right else -1), (1 if up else -1)
        cx, cy = C + sx * r, MID + sy * r
        a0 = {(1, 1): 180, (-1, 1): 270, (-1, -1): 0, (1, -1): 90}[(sx, sy)]
        arc = ring(cx - r - u / 2, cy - r - u / 2, cx + r + u / 2, cy + r + u / 2, u, u, a0, a0 + 90, K)
        level = rect(cx, MID - u / 2, W, MID + u / 2) if right else rect(0, MID - u / 2, cx, MID + u / 2)
        upright = rect(C - u / 2, cy, C + u / 2, TOP) if up else rect(C - u / 2, BOTTOM, C + u / 2, cy)
        return arc + level + upright
    return draw


GLYPHS["╭"], GLYPHS["╮"], GLYPHS["╯"], GLYPHS["╰"] = corner(1, 0), corner(0, 0), corner(0, 1), corner(1, 1)


def _slash(g, rising):
    a, b = (0, BOTTOM), (W, TOP)
    if not rising:
        a, b = (0, TOP), (W, BOTTOM)
    ext = lambda p, q, k: (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)
    return stroke([ext(a, b, -0.2), ext(a, b, 1.2)], g.u) & rect(0, BOTTOM, W, TOP)


GLYPHS["╱"] = lambda g: _slash(g, True)
GLYPHS["╲"] = lambda g: _slash(g, False)
GLYPHS["╳"] = lambda g: _slash(g, True) + _slash(g, False)

# --- Blocks -------------------------------------------------------------------------------------------------------


def block(x0, y0, x1, y1):
    """A part of the cell, given as fractions of its width and height."""
    return lambda g: rect(W * x0, BOTTOM + H * y0, W * x1, BOTTOM + H * y1)


GLYPHS["▀"] = block(0, 0.5, 1, 1)
GLYPHS["▐"] = block(0.5, 0, 1, 1)
GLYPHS["▔"] = block(0, 7 / 8, 1, 1)
GLYPHS["▕"] = block(7 / 8, 0, 1, 1)
for i in range(1, 9):
    GLYPHS[chr(0x2580 + i)] = block(0, 0, 1, i / 8)  # ▁ to █
    GLYPHS[chr(0x2590 - i)] = block(0, 0, i / 8, 1)  # ▏ to █, counting back from the right-hand end of the row

QUARTERS = {"ul": (0, 0.5, 0.5, 1), "ur": (0.5, 0.5, 1, 1), "ll": (0, 0, 0.5, 0.5), "lr": (0.5, 0, 1, 0.5)}


def quarters(*names):
    def draw(g):
        return sum(rect(W * a, BOTTOM + H * b, W * c, BOTTOM + H * d) for a, b, c, d in (QUARTERS[n] for n in names))
    return draw


for ch, names in {"▖": ["ll"], "▗": ["lr"], "▘": ["ul"], "▙": ["ul", "ll", "lr"], "▚": ["ul", "lr"],
                  "▛": ["ul", "ur", "ll"], "▜": ["ul", "ur", "lr"], "▝": ["ur"], "▞": ["ur", "ll"],
                  "▟": ["ur", "ll", "lr"]}.items():
    GLYPHS[ch] = quarters(*names)


def shade(level):
    """A grid of small squares: one in four inked (1), every other one (2), or all but one in four (3)."""
    cols, rows = 12, 24
    cw, rh = W / cols, H / rows
    cell = lambda c, r: (c * cw, BOTTOM + r * rh, (c + 1) * cw, BOTTOM + (r + 1) * rh)
    grid = [(c, r) for r in range(rows) for c in range(cols)]

    def draw(g):
        if level == 2:
            return tiles([cell(c, r) for c, r in grid if (c + r) % 2 == 0])
        sparse = [cell(c, r) for c, r in grid if r % 2 == 0 and c % 2 == (r // 2) % 2]
        return tiles(sparse) if level == 1 else rect(0, BOTTOM, W, TOP) - tiles(sparse)
    return draw


GLYPHS["░"], GLYPHS["▒"], GLYPHS["▓"] = shade(1), shade(2), shade(3)

# --- Braille ------------------------------------------------------------------------------------------------------
# Dots 1 2 3 7 run down the left column and 4 5 6 8 down the right.

DOTS = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (0, 3), (1, 3)]


def braille(bits):
    def draw(g):
        r = 52 + g.w * 0.22
        out = Shape()
        pen = out.path.getPen()
        for bit, (col, row) in enumerate(DOTS):
            if bits >> bit & 1:
                blob(182 + col * 236, 670 - row * 212, r).path.draw(pen)
        return out
    return draw


for bits in range(256):
    GLYPHS[chr(0x2800 + bits)] = braille(bits)
