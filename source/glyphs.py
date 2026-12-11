"""Every character of Repute Mono, drawn with the kit in shapes.py.

A drawing is a function that takes a Kit (the stroke weight and the shared measurements) and returns a Shape. The same
drawings make every weight: only the stroke width changes. Coordinates are font units on a 600 unit wide cell, with
the baseline at 0, lowercase 530 tall and capitals 700 tall.

To change a letter, edit its function and run build.py. To add one, write a function under `@glyph("…")`.
"""
import math

from shapes import Shape, blob, curve, pointed, polygon, rect, ring, stroke

W = 600  # every character is this wide
CAP, XH, ASC, DESC = 700, 530, 740, -200
O = 10  # how far round letters pass the baseline and the top line, so they look as tall as flat ones
TOP, BOTTOM = 1020, -300  # the full line: box drawing and blocks fill it so that rows join
MID = (TOP + BOTTOM) // 2
AXIS = 340  # the height that + - = and arrows are centred on
POINT = 16  # how far a sharp corner passes the line it points at, for the same reason
KR = 0.59  # roundness of bowls: slightly squarer than an ellipse, which sits better in a narrow cell
C = W / 2

GLYPHS = {}


def glyph(*chars):
    def register(fn):
        for ch in chars:
            GLYPHS[ch] = fn
        return fn
    return register


class Kit:
    def __init__(self, w):
        self.w = w  # upright strokes
        self.t = round(w * 0.88)  # level strokes are a little thinner, so they look the same
        self.n = round(w * 0.84)  # strokes in crowded letters (m, w, @)
        self.u = round(w * 0.9)  # box-drawing lines
        self.l, self.r = 56, W - 56  # outer edges of straight-sided letters
        self.RL, self.RR = 44, W - 44  # outer edges of round letters
        self.cache = {}

    def get(self, ch):
        """Another character's shape, for letters built from letters."""
        if ch not in self.cache:
            self.cache[ch] = GLYPHS[ch](self)
        return self.cache[ch]

    def v(self, x, y0, y1, a="c", w=None):
        """An upright stroke. x is its centre (c), left edge (l) or right edge (r)."""
        w = self.w if w is None else w
        x0 = {"c": x - w / 2, "l": x, "r": x - w}[a]
        return rect(x0, y0, x0 + w, y1)

    def h(self, x0, x1, y, a="c", t=None):
        """A level stroke. y is its centre (c), bottom edge (b) or top edge (t)."""
        t = self.t if t is None else t
        y0 = {"c": y - t / 2, "b": y, "t": y - t}[a]
        return rect(x0, y0, x1, y0 + t)

    def s(self, points, cuts="bb", w=None):
        return stroke(points, self.w if w is None else w, cuts)

    def o(self, x0, y0, x1, y1, a0=None, a1=None, w=None, t=None, k=KR):
        w = self.w if w is None else w
        t = (self.t if w == self.w else round(w * 0.88)) if t is None else t
        return ring(x0, y0, x1, y1, w, t, a0, a1, k)

    def c(self, path, w=None):
        return curve(path, (self.w + self.t) / 2 if w is None else w)

    def dot(self, x, y, r=None):
        return blob(x, y, self.w * 0.76 if r is None else r)

    def bowl(self, x0, y0, y1, x1, rx):
        """The bowl of B, D, P and R: two level strokes from x0 that turn through a half ellipse reaching x1."""
        half = self.o(x1 - 2 * rx, y0, x1, y1) & rect(x1 - rx, y0 - 50, x1 + 50, y1 + 50)
        return half + self.h(x0, x1 - rx + 1, y0, "b") + self.h(x0, x1 - rx + 1, y1, "t")

    @staticmethod
    def hx(dx, dy, w):
        """How wide a sloping stroke is, measured level."""
        return w * math.hypot(dx, dy) / abs(dy)

    @staticmethod
    def at(p, q, y):
        """The x at height y on the line through p and q."""
        return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])


def clip(shape, x0=-3000, y0=-3000, x1=3000, y1=3000):
    return shape & rect(x0, y0, x1, y1)


def turned(shape, deg, ox=C, oy=AXIS):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return shape.map(lambda x, y: (ox + (x - ox) * ca - (y - oy) * sa, oy + (x - ox) * sa + (y - oy) * ca))


def mirror(shape):
    return shape.flipped(cx=C)


# --- Capitals ---------------------------------------------------------------------------------------------------

def _apex(g, height, foot, bar=None, w=None):
    """Two strokes meeting in a point at the top: A, and upside down V."""
    d = (g.w if w is None else w) * 0.97
    hx = g.hx(C - foot, height, d)
    a, tip, b = (foot + hx / 2, 0), (C, height + POINT), (W - foot - hx / 2, 0)
    out = pointed([a, tip, b], d)
    if bar is not None:
        y = bar + g.t / 2
        out += g.h(g.at(a, tip, y), g.at(b, tip, y), bar, "b", round(g.t * 0.95))
    return out


@glyph("A", "Α")
def _(g):
    return _apex(g, CAP, 34, bar=180)


@glyph("Λ")
def _(g):
    return _apex(g, CAP, 34)


@glyph("Δ")
def _(g):
    return _apex(g, CAP, 34) + g.h(40, W - 40, 0, "b")


@glyph("V")
def _(g):
    return _apex(g, CAP, 34).flipped(cy=CAP / 2)


@glyph("B", "Β")
def _(g):
    ym = 372
    return g.v(g.l + 6, 0, CAP, "l") + g.bowl(g.l + 6, ym - g.t / 2, CAP, 520, 172) + g.bowl(g.l + 6, 0, ym + g.t / 2, 550, 190)


@glyph("C")
def _(g):
    return g.o(g.RL + 4, -O, g.RR + 4, CAP + O, 43, 317)


@glyph("D")
def _(g):
    return g.v(g.l, 0, CAP, "l") + g.bowl(g.l, 0, CAP, g.RR - 2, 262)


@glyph("E", "Ε")
def _(g):
    x = 78
    return g.v(x, 0, CAP, "l") + g.h(x, 530, CAP, "t") + g.h(x, 486, 362) + g.h(x, 540, 0, "b")


@glyph("F")
def _(g):
    x = 88
    return g.v(x, 0, CAP, "l") + g.h(x, 540, CAP, "t") + g.h(x, 490, 352)


@glyph("G")
def _(g):
    box = (g.RL + 2, -O, g.RR - 2, CAP + O)
    side = clip(g.o(*box), x0=C, y0=CAP / 2 - g.t, y1=CAP / 2 + 12)  # carries the arc down to the foot of the bar
    return g.o(*box, 41, 360) + side + g.h(308, g.RR - 2 - g.w / 2, CAP / 2, "t")


@glyph("H", "Η")
def _(g):
    return g.v(g.l, 0, CAP, "l") + g.v(g.r, 0, CAP, "r") + g.h(g.l, g.r, 362)


@glyph("I", "Ι")
def _(g):
    return g.v(C, 0, CAP) + g.h(112, 488, CAP, "t") + g.h(112, 488, 0, "b")


@glyph("J")
def _(g):
    x = g.r - 26
    return g.v(x, 219, CAP, "r") + g.o(62, -O, x, 480, 194, 360) + g.h(250, x, CAP, "t")


def _chevron(g, height, vertex, low):
    """The arm and leg of K and k: one stroke that bends where it touches the stem."""
    hx = g.hx(350, height / 2, g.w)
    return g.s([(g.r - 8 - hx / 2, height), (vertex, low), (g.r + 2 - hx / 2, 0)], "hh")


@glyph("K", "Κ")
def _(g):
    return g.v(g.l + 4, 0, CAP, "l") + _chevron(g, CAP, g.l + 4 + g.w * 1.05, 352)


@glyph("L")
def _(g):
    return g.v(92, 0, CAP, "l") + g.h(92, 540, 0, "b")


@glyph("M", "Μ")
def _(g):
    hx = g.hx(70, CAP, g.n)
    return pointed([(34 + hx / 2, 0), (106, CAP + POINT), (C, 170), (W - 106, CAP + POINT), (W - 34 - hx / 2, 0)], g.n)


@glyph("N", "Ν")
def _(g):
    sw = g.w * 0.94
    return pointed([(g.l + sw / 2, 0), (g.l, CAP + POINT), (g.r, -POINT), (g.r - sw / 2, CAP)], sw)


@glyph("O", "Ο")
def _(g):
    return g.o(g.RL, -O, g.RR, CAP + O)


@glyph("P", "Ρ")
def _(g):
    return g.v(g.l + 10, 0, CAP, "l") + g.bowl(g.l + 10, 300, CAP, 550, 200)


@glyph("Q")
def _(g):
    return g.get("O") + g.s([(338, 180), (540, -118)], "bb", g.w * 0.95)


@glyph("R")
def _(g):
    x, y = g.l + 6, 318
    hx = g.hx(240, y, g.w)
    leg = g.s([(292, y + g.t), (g.r + 6 - hx / 2, 0)], "hh")
    return g.v(x, 0, CAP, "l") + g.bowl(x, y, CAP, 540, 196) + leg


def _s(g, x0, y0, x1, y1, w=None):
    """The S curve, fitted to a box. The spine runs downhill through the middle; the lower half is a touch wider."""
    w = (g.w + g.t) / 2 if w is None else w
    x0, y0, x1, y1 = x0 + w / 2, y0 + w / 2, x1 - w / 2, y1 - w / 2
    p = lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v)
    return curve([
        p(0.95, 0.79),
        (p(0.88, 0.93), p(0.72, 1.0), p(0.5, 1.0)),
        (p(0.25, 1.0), p(0.05, 0.9), p(0.05, 0.745)),
        (p(0.05, 0.6), p(0.25, 0.55), p(0.5, 0.5)),
        (p(0.76, 0.45), p(0.97, 0.41), p(0.97, 0.262)),
        (p(0.97, 0.1), p(0.76, 0.0), p(0.5, 0.0)),
        (p(0.27, 0.0), p(0.1, 0.07), p(0.02, 0.215)),
    ], w)


@glyph("S")
def _(g):
    return _s(g, 62, -O, 540, CAP + O)


@glyph("T", "Τ")
def _(g):
    return g.v(C, 0, CAP) + g.h(g.RL, g.RR, CAP, "t")


@glyph("U")
def _(g):
    return g.v(g.l, 239, CAP, "l") + g.v(g.r, 239, CAP, "r") + g.o(g.l, -O, g.r, 520, 180, 360)


@glyph("W")
def _(g):
    hx = g.hx(138, CAP, g.n)
    return pointed([(28 + hx / 2, CAP), (166, -POINT), (C, CAP + POINT), (434, -POINT), (W - 28 - hx / 2, CAP)], g.n)


@glyph("X", "Χ")
def _(g):
    hx = g.hx(400, CAP, g.w)
    one = g.s([(50 + hx / 2, 0), (W - 54 - hx / 2, CAP)], "hh")
    return one + mirror(one)


@glyph("Y", "Υ")
def _(g):
    hx = g.hx(215, 360, g.w)
    arms = g.s([(42 + hx / 2, CAP), (C, 330), (W - 42 - hx / 2, CAP)], "hh")
    return arms + g.v(C, 0, 340)


@glyph("Z", "Ζ")
def _(g):
    hx = g.hx(420, CAP, g.w)
    return g.h(66, 534, CAP, "t") + g.h(58, 544, 0, "b") + g.s([(534 - hx / 2, CAP), (58 + hx / 2, 0)], "hh")


# --- Greek capitals that Latin doesn't share ----------------------------------------------------------------------

@glyph("Γ")
def _(g):
    return g.v(92, 0, CAP, "l") + g.h(92, 540, CAP, "t")


@glyph("Θ")
def _(g):
    return g.get("O") + g.h(200, 400, CAP / 2)


@glyph("Ξ")
def _(g):
    return g.h(70, 530, CAP, "t") + g.h(120, 480, CAP / 2) + g.h(70, 530, 0, "b")


@glyph("Π")
def _(g):
    return g.v(g.l, 0, CAP, "l") + g.v(g.r, 0, CAP, "r") + g.h(g.l, g.r, CAP, "t")


@glyph("Σ")
def _(g):
    hx = g.hx(250, 350, g.w)
    bend = g.s([(76 + hx / 2, CAP), (340, CAP / 2), (76 + hx / 2, 0)], "hh")
    return g.h(76, 530, CAP, "t") + g.h(76, 540, 0, "b") + bend


@glyph("Φ")
def _(g):
    return g.o(g.RL, 110, g.RR, 590) + g.v(C, 0, CAP)


@glyph("Ψ")
def _(g):
    return g.v(C, 0, CAP) + g.v(g.l, 470, CAP, "l") + g.v(g.r, 470, CAP, "r") + g.o(g.l, 230, g.r, 710, 180, 360)


@glyph("Ω")
def _(g):
    arc = g.o(g.RL, 60, g.RR, CAP + O, -62, 242)
    return arc + g.h(g.RL + 6, 250, 0, "b") + g.h(350, g.RR - 6, 0, "b") + g.v(206, 0, 150, "l", g.n) + g.v(394, 0, 150, "r", g.n)


@glyph("π")
def _(g):
    return g.h(50, 550, XH, "t") + g.v(150, 0, XH, "l") + g.v(450, 0, XH, "r")


# --- Lowercase ------------------------------------------------------------------------------------------------------

def _round(g, x0=None, x1=None):
    return g.o(g.RL + 2 if x0 is None else x0, -O, g.RR - 2 if x1 is None else x1, XH + O)


def _arch(g, x0, x1, ry, w=None, top=XH):
    """The shoulder of n, h and m: a half ring from x0 to x1 and the stroke that drops from it."""
    w = g.w if w is None else w
    cy = top + O - ry
    return g.o(x0, cy - ry, x1, top + O, 0, 180, w=w, t=g.t) + g.v(x1, 0, cy + 16, "r", w)


@glyph("a")
def _(g):
    x = g.r - 8
    top = g.o(84, 140, x, XH + O, 0, 153)
    return top + g.v(x, 0, 356, "r") + g.o(g.RL + 2, -O, x, 322)


@glyph("b")
def _(g):
    return g.v(g.l, 0, ASC, "l") + _round(g, x0=g.l)


@glyph("c")
def _(g):
    return g.o(g.RL + 6, -O, g.RR + 2, XH + O, 45, 315)


@glyph("d")
def _(g):
    return mirror(g.get("b"))


@glyph("e")
def _(g):
    box = (g.RL + 2, -O, g.RR - 2, XH + O)
    y = XH / 2 + 8
    side = clip(g.o(*box), x0=C, y0=y - g.t, y1=XH / 2 + 12)  # carries the arc down to the foot of the bar
    return g.o(*box, 0, 320) + side + g.h(box[0] + g.w / 2, box[2] - g.w / 2, y, "t")


@glyph("f")
def _(g):
    x = 246
    hook = g.o(x - g.w / 2, 385, 552, ASC + O, 32, 180)
    return g.v(x, 0, 584) + hook + g.h(90, 492, XH, "t")


@glyph("g")
def _(g):
    x = g.r
    hook = g.o(66, DESC - O, x, 108, 202, 360)
    return _round(g, x1=x) + g.v(x, -67, XH, "r") + hook


@glyph("h")
def _(g):
    return g.v(g.l, 0, ASC, "l") + _arch(g, g.l, g.r, 232)


def _dotless_i(g):
    x = 308
    return g.v(x, 0, XH) + g.h(132, x, XH, "t") + g.h(92, 524, 0, "b")


@glyph("ı")
def _(g):
    return _dotless_i(g)


@glyph("i")
def _(g):
    return _dotless_i(g) + g.dot(302, XH + 190)


def _dotless_j(g):
    x = 372
    hook = g.o(84, DESC - O, x + g.w / 2, 130, 196, 360)
    return g.v(x, -56, XH) + hook + g.h(180, x, XH, "t")


@glyph("ȷ")
def _(g):
    return _dotless_j(g)


@glyph("j")
def _(g):
    return _dotless_j(g) + g.dot(366, XH + 190)


@glyph("k")
def _(g):
    return g.v(g.l + 8, 0, ASC, "l") + _chevron(g, XH, g.l + 8 + g.w * 1.05, 262)


@glyph("l")
def _(g):
    x = 308
    return g.v(x, 0, ASC) + g.h(126, x, ASC, "t") + g.h(92, 524, 0, "b")


@glyph("m")
def _(g):
    n, x0, x1 = g.n, 38, W - 38
    return g.v(x0, 0, XH, "l", n) + _arch(g, x0, C + n / 2, 178, n) + _arch(g, C - n / 2, x1, 178, n)


@glyph("n")
def _(g):
    return g.v(g.l, 0, XH, "l") + _arch(g, g.l, g.r, 232)


@glyph("o")
def _(g):
    return _round(g)


@glyph("p")
def _(g):
    return g.v(g.l, DESC, XH, "l") + _round(g, x0=g.l)


@glyph("q")
def _(g):
    return mirror(g.get("p"))


@glyph("r")
def _(g):
    x = 156
    arc = g.o(x, 136, 560, XH + O, 30, 180)
    return g.v(x, 0, XH, "l") + arc + g.h(68, x + g.w, XH, "t") + g.h(56, 380, 0, "b")


@glyph("s")
def _(g):
    return _s(g, 72, -O, 530, XH + O)


@glyph("t")
def _(g):
    x = 236
    hook = g.o(x - g.w / 2, -O, 548, 300, 180, 324)
    return g.v(x, 129, XH + 150) + hook + g.h(76, 492, XH, "t")


@glyph("u")
def _(g):
    return g.get("n").flipped(cx=C, cy=XH / 2)


@glyph("v")
def _(g):
    return _apex(g, XH, 48).flipped(cy=XH / 2)


@glyph("w")
def _(g):
    hx = g.hx(136, XH, g.n)
    return pointed([(26 + hx / 2, XH), (166, -POINT), (C, XH + POINT), (434, -POINT), (W - 26 - hx / 2, XH)], g.n)


@glyph("x")
def _(g):
    hx = g.hx(400, XH, g.w)
    one = g.s([(52 + hx / 2, 0), (W - 56 - hx / 2, XH)], "hh")
    return one + mirror(one)


@glyph("y")
def _(g):
    hx = g.hx(245, XH, g.w)
    a, b = (W - 50 - hx / 2, XH), (212, DESC)
    return g.s([a, b], "hh") + g.s([(50 + hx / 2, XH), (g.at(a, b, 70), 70)], "hh")


@glyph("z")
def _(g):
    hx = g.hx(400, XH, g.w)
    return g.h(72, 528, XH, "t") + g.h(62, 540, 0, "b") + g.s([(528 - hx / 2, XH), (62 + hx / 2, 0)], "hh")


# --- Figures ----------------------------------------------------------------------------------------------------

@glyph("0")
def _(g):
    return g.o(62, -O, 538, CAP + O) + blob(C, CAP / 2, g.w * 0.6, g.w * 1.08)


@glyph("1")
def _(g):
    x = 318
    hx = g.hx(180, 190, g.w * 0.92)
    flag = g.s([(118, 505), (x + g.w / 2 - hx / 2, CAP)], "bh", g.w * 0.92)
    return g.v(x, 0, CAP) + g.h(104, 530, 0, "b") + clip(flag, x1=x)


@glyph("2")
def _(g):
    w = (g.w + g.t) / 2
    x0, x1, top = 70 + w / 2, 532 - w / 2, CAP + O - w / 2
    path = [
        (x0 + 4, 505),
        ((x0 + 4, 640), (190, top), (296, top)),
        ((412, top), (x1, 632), (x1, 512)),
        ((x1, 380), (290, 250), (70, 30)),
    ]
    return clip(curve(path, w), x0=62, y0=0) + g.h(62, 542, 0, "b")


@glyph("3")
def _(g):
    ym = 374
    return g.o(90, ym - g.t / 2, 514, CAP + O, -90, 150) + g.o(62, -O, 538, ym + g.t / 2, -152, 90)


@glyph("4")
def _(g):
    x, bar = 452, 172
    hx = g.hx(330, CAP - bar, g.w)
    diag = g.s([(x - hx / 2, CAP), (38 + hx / 2, bar)], "hh")
    return g.v(x, 0, CAP, "r") + g.h(38, 566, bar, "b") + diag


@glyph("5")
def _(g):
    x, top = 112, 448
    bowl = g.o(48, -O, 546, top, -150, 90)
    return g.h(x, 520, CAP, "t") + g.v(x, top - g.t, CAP, "l") + g.h(x, 298, top, "t") + bowl


@glyph("6")
def _(g):
    cy = 221
    sweep = g.o(56, cy - (CAP + O - cy), 56 + 580, CAP + O, 58, 180)
    return g.o(56, -O, 544, 452) + sweep


@glyph("7")
def _(g):
    hx = g.hx(300, CAP, g.w)
    return g.h(62, 540, CAP, "t") + g.s([(540 - hx / 2, CAP), (238, 0)], "hh")


@glyph("8")
def _(g):
    ym = 372
    return g.o(86, ym - g.t / 2, 514, CAP + O) + g.o(58, -O, 542, ym + g.t / 2)


@glyph("9")
def _(g):
    return g.get("6").flipped(cx=C, cy=CAP / 2)


# --- Punctuation --------------------------------------------------------------------------------------------------

def _tick(g, x, y, drop=215, w=None):
    """The mark of a comma or a quote: a short stroke leaning left, hanging from (x, y)."""
    w = g.w * 1.12 if w is None else w
    return g.s([(x + 22, y), (x - 44, y - drop)], "hb", w)


@glyph(".")
def _(g):
    return g.dot(C, g.w * 0.76)


@glyph(",", "‚")
def _(g):
    return _tick(g, C, g.w * 1.5)


@glyph(":")
def _(g):
    r = g.w * 0.76
    return g.dot(C, r) + g.dot(C, XH - r - 14)


@glyph(";")
def _(g):
    return _tick(g, C, g.w * 1.5) + g.dot(C, XH - g.w * 0.76 - 14)


@glyph("!")
def _(g):
    return g.v(C, 238, CAP, w=g.w * 1.06) + g.dot(C, g.w * 0.76)


@glyph("?")
def _(g):
    hook = g.o(92, 334, 508, CAP + O, -90, 160)
    return hook + g.v(C, 238, 334 + g.t) + g.dot(C, g.w * 0.76)


@glyph("¡")
def _(g):
    return g.get("!").flipped(cy=(CAP + DESC) / 2)


@glyph("¿")
def _(g):
    return g.get("?").flipped(cx=C, cy=(CAP + DESC) / 2)


@glyph("'")
def _(g):
    return g.v(C, 462, ASC + 10, w=g.w * 1.05)


@glyph('"')
def _(g):
    return g.v(196, 462, ASC + 10, w=g.w * 1.02) + g.v(404, 462, ASC + 10, w=g.w * 1.02)


@glyph("’")
def _(g):
    return _tick(g, C, ASC + 10)


@glyph("‘")
def _(g):
    return g.get("’").flipped(cx=C, cy=ASC + 10 - 215 / 2)


@glyph("”", "❞")
def _(g):
    return _tick(g, 196, ASC + 10, w=g.w * 1.02) + _tick(g, 404, ASC + 10, w=g.w * 1.02)


@glyph("“", "❝")
def _(g):
    return g.get("”").flipped(cx=C, cy=ASC + 10 - 215 / 2)


@glyph("„")
def _(g):
    return _tick(g, 196, g.w * 1.5, w=g.w * 1.02) + _tick(g, 404, g.w * 1.5, w=g.w * 1.02)


@glyph("`")
def _(g):
    return g.s([(206, 770), (350, 612)], "bb", g.n)


@glyph("´")
def _(g):
    return mirror(g.get("`"))


@glyph("^")
def _(g):
    return clip(g.s([(140, 392), (C, CAP + g.n * 0.5), (460, 392)], "bb", g.n), y1=CAP)


@glyph("~")
def _(g):
    return curve([(92, 296), ((150, 420), (236, 410), (C, AXIS)), ((364, 270), (450, 260), (508, 384))], g.t)


@glyph("*")
def _(g):
    y, r = 432, 168
    arms = [g.s([(C - r * math.cos(a), y - r * math.sin(a)), (C + r * math.cos(a), y + r * math.sin(a))], "bb", g.n * 0.9)
            for a in (math.radians(90), math.radians(30), math.radians(150))]
    return sum(arms)


@glyph("+")
def _(g):
    return g.h(96, 504, AXIS) + g.v(C, AXIS - 204, AXIS + 204, w=g.t)


@glyph("-")
def _(g):
    return g.h(120, 480, 300)


@glyph("−")
def _(g):
    return g.h(96, 504, AXIS)


@glyph("–")
def _(g):
    return g.h(60, 540, 300)


@glyph("—")
def _(g):
    return g.h(0, W, 300)


@glyph("=")
def _(g):
    return g.h(96, 504, AXIS + 88) + g.h(96, 504, AXIS - 88)


@glyph("_")
def _(g):
    return g.h(30, 570, -130, "b")


@glyph("/")
def _(g):
    hx = g.hx(370, 920, g.w)
    return g.s([(92 + hx / 2, -130), (508 - hx / 2, 790)], "hh")


@glyph("\\")
def _(g):
    return mirror(g.get("/"))


@glyph("|")
def _(g):
    return g.v(C, -190, 800)


@glyph("¦")
def _(g):
    return g.v(C, -190, 220) + g.v(C, 390, 800)


@glyph("(")
def _(g):
    return curve([(412, 800), ((212, 620), (212, 30), (412, -150))], g.w)


@glyph(")")
def _(g):
    return mirror(g.get("("))


@glyph("[")
def _(g):
    x = 196
    return g.v(x, -150, 800, "l") + g.h(x, 452, 800, "t") + g.h(x, 452, -150, "b")


@glyph("]")
def _(g):
    return mirror(g.get("["))


@glyph("{")
def _(g):
    w, x, y = g.w * 0.96, 318, 325
    top = curve([(456, 800 - w / 2), ((372, 800 - w / 2), (x, 770), (x, 690)), (x, y + 105), ((x, y + 40), (270, y), (150, y))], w)
    return top + top.flipped(cy=y)


@glyph("}")
def _(g):
    return mirror(g.get("{"))


@glyph("<")
def _(g):
    return g.s([(486, 572), (112, AXIS), (486, 108)], "bb", g.t)


@glyph(">")
def _(g):
    return mirror(g.get("<"))


@glyph("‹")
def _(g):
    return g.s([(390, 470), (226, 290), (390, 110)], "bb", g.t)


@glyph("›")
def _(g):
    return mirror(g.get("‹"))


@glyph("«")
def _(g):
    one = g.s([(300, 470), (136, 290), (300, 110)], "bb", g.n)
    return one + one.moved(dx=216)


@glyph("»")
def _(g):
    return mirror(g.get("«"))


@glyph("@")
def _(g):
    n = min(round(g.w * 0.8), 84)
    x = 572
    outer = g.o(30, -140, x, CAP + O, 0, 305, w=n)
    return outer + g.v(x, 128, 296, "r", n) + g.o(226, 128, x, 462, w=n)


@glyph("#")
def _(g):
    n = g.n
    bars = g.h(40, 560, 468, t=round(n * 0.92)) + g.h(40, 560, 232, t=round(n * 0.92))
    return bars + (g.v(214, 20, 680, w=n) + g.v(386, 20, 680, w=n)).slanted(0.1, CAP / 2)


@glyph("$")
def _(g):
    return _s(g, 66, 30, 536, CAP - 30) + g.v(C, -70, CAP + 70, w=g.n * 0.9)


@glyph("%")
def _(g):
    n = round(g.w * 0.78)
    hx = g.hx(420, CAP, n)
    slash = g.s([(70 + hx / 2, 0), (530 - hx / 2, CAP)], "hh", n)
    return g.o(30, 388, 292, CAP + O, w=n) + g.o(308, -O, 570, 312, w=n) + slash


@glyph("&")
def _(g):
    w = (g.w + g.t) / 2
    top, bot = CAP + O - w / 2, -O + w / 2
    path = [
        (578, -30),
        (226, 444),
        ((190, 492), (170, 534), (170, 574)),
        ((170, 650), (224, top), (300, top)),
        ((378, top), (430, 652), (430, 580)),
        ((430, 500), (372, 452), (296, 400)),
        ((180, 322), (66 + w / 2, 280), (66 + w / 2, 186)),
        ((66 + w / 2, 70), (150, bot), (262, bot)),
        ((400, bot), (504, 120), (540, 350)),
    ]
    return clip(curve(path, w), y0=-O) - rect(430, -100, 700, 0)


# --- Signs --------------------------------------------------------------------------------------------------------

@glyph("·")
def _(g):
    # The interpunct that separates words in Roman inscriptions: a small triangle, not a round dot.
    r = 58 + g.w * 0.6
    return polygon([(C - r, 290 - r * 0.72), (C + r, 290 - r * 0.72), (C, 290 + r)])


@glyph("•")
def _(g):
    return blob(C, AXIS, 118)


@glyph("…")
def _(g):
    r = g.w * 0.62
    return g.dot(100, r, r) + g.dot(C, r, r) + g.dot(500, r, r)


@glyph("×")
def _(g):
    one = g.s([(C - 160, AXIS - 160), (C + 160, AXIS + 160)], "bb", g.t)
    return one + mirror(one)


@glyph("✕", "✗")
def _(g):
    one = g.s([(C - 215, AXIS - 215), (C + 215, AXIS + 215)], "bb", g.w)
    return one + mirror(one)


@glyph("✓")
def _(g):
    return g.s([(62, 330), (226, 130), (544, 640)], "bb", g.w)


@glyph("÷")
def _(g):
    r = g.w * 0.66
    return g.h(96, 504, AXIS) + g.dot(C, AXIS + 190, r) + g.dot(C, AXIS - 190, r)


@glyph("±")
def _(g):
    return g.h(96, 504, 420) + g.v(C, 420 - 176, 420 + 176, w=g.t) + g.h(96, 504, 96, "b")


@glyph("≠")
def _(g):
    return g.get("=") + g.s([(196, AXIS - 250), (404, AXIS + 250)], "bb", g.n * 0.9)


@glyph("≡", "≣")
def _(g):
    return g.h(96, 504, AXIS + 170) + g.h(96, 504, AXIS) + g.h(96, 504, AXIS - 170)


@glyph("≈")
def _(g):
    wave = g.get("~")
    return wave.moved(dy=95) + wave.moved(dy=-95)


@glyph("≤")
def _(g):
    return g.s([(486, 600), (112, 410), (486, 220)], "bb", g.t) + g.h(104, 496, 60, "b")


@glyph("≥")
def _(g):
    return mirror(g.get("≤"))


@glyph("¬")
def _(g):
    return g.h(96, 504, AXIS) + g.v(504, AXIS - 190, AXIS, "r", g.t)


@glyph("°")
def _(g):
    return g.o(180, 450, 420, CAP + O, w=round(g.w * 0.72), k=0.5523)


@glyph("†")
def _(g):
    return g.v(C, -120, CAP + 20, w=g.t) + g.h(120, 480, 470)


@glyph("‡")
def _(g):
    return g.v(C, -120, CAP + 20, w=g.t) + g.h(120, 480, 490) + g.h(120, 480, 110)


@glyph("¶")
def _(g):
    n = g.n
    bowl = (blob(292, 500, 232, 210) & rect(0, 0, 292, 800)) + rect(290, CAP - g.t, 500, CAP)
    return bowl + g.v(292, -120, CAP, "l", n) + g.v(500, -120, CAP, "r", n)


@glyph("©")
def _(g):
    n = round(g.w * 0.62)
    return g.o(20, 80, 580, 640, w=n, k=0.5523) + g.o(180, 220, 430, 500, 48, 312, w=n)


@glyph("®")
def _(g):
    n = round(g.w * 0.62)
    letter = g.v(206, 220, 500, "l", n) + (g.o(250, 360, 410, 500, w=n) & rect(330, 300, 500, 600))
    letter += rect(206, 500 - round(n * 0.88), 331, 500) + rect(206, 360, 331, 360 + round(n * 0.88))
    return g.o(20, 80, 580, 640, w=n, k=0.5523) + letter + g.s([(300, 366), (410, 220)], "hh", n)


@glyph("⌘")
def _(g):
    n = round(g.w * 0.8)
    d, r = 108, 92  # half the square, and the outer radius of each loop
    k = d + r - n / 2  # from the centre to the middle of a loop
    out = Shape()
    for sx in (-1, 1):
        for sy in (-1, 1):
            out += ring(C + sx * k - r, AXIS + sy * k - r, C + sx * k + r, AXIS + sy * k + r, n, n)
        out += g.v(C + sx * d, AXIS - k, AXIS + k, w=n) + rect(C - k, AXIS + sx * d - n / 2, C + k, AXIS + sx * d + n / 2)
    return out


# --- Money --------------------------------------------------------------------------------------------------------

@glyph("¢")
def _(g):
    return g.get("c") + g.v(C + 10, -96, XH + 96, w=g.n * 0.85)


@glyph("€")
def _(g):
    t = round(g.t * 0.9)
    return g.o(96, -O, 580, CAP + O, 46, 314) + g.h(24, 430, 415, t=t) + g.h(24, 400, 285, t=t)


@glyph("£")
def _(g):
    x = 176
    return g.o(x, 320, 536, CAP + O, 22, 180) + g.v(x, 40, 532, "l") + g.h(70, 440, 350) + g.h(70, 544, 0, "b")


@glyph("¥")
def _(g):
    t = round(g.t * 0.85)
    return g.get("Y") + g.h(110, 490, 300, t=t) + g.h(110, 490, 160, t=t)


# --- Other Latin letters ----------------------------------------------------------------------------------------

@glyph("ß")
def _(g):
    x = g.l + 6
    upper = g.o(x, 372, 484, ASC + O, -78, 180)
    lower = g.o(196, -O, 552, 424, -140, 102)
    return g.v(x, 0, 578, "l") + upper + lower


@glyph("æ")
def _(g):
    n = min(g.n, 84)
    a = g.o(30, -O, C + n / 2, 316, w=n) + g.o(62, 150, C + n / 2, XH + O, 0, 150, w=n) + g.v(C, 0, 362, w=n)
    box, y = (C - n / 2 + 4, -O - 2, 574, XH + O), XH / 2 + 8
    return a + g.o(*box, -13, 314, w=n) + g.h(C, 572 - n / 2, y, "t")


@glyph("Æ")
def _(g):
    n = g.n
    hx = g.hx(250, CAP, n)
    a, top = (24 + hx / 2, 0), (C - hx / 2 + n, CAP)
    diag = g.s([a, top], "hh", n)
    bars = g.h(C, 566, CAP, "t") + g.h(C, 536, 362) + g.h(C, 572, 0, "b") + g.h(g.at(a, top, 200), C + 4, 180, "b")
    return diag + g.v(C, 0, CAP, "l", n) + bars


@glyph("ø")
def _(g):
    return g.get("o") + g.s([(96, -56), (504, XH + 56)], "bb", g.n * 0.72)


@glyph("Ø")
def _(g):
    return g.get("O") + g.s([(84, -60), (516, CAP + 60)], "bb", g.n * 0.72)


@glyph("Ð")
def _(g):
    return g.get("D") + g.h(4, 306, 362)


@glyph("Þ")
def _(g):
    return g.v(g.l + 10, 0, CAP, "l") + g.bowl(g.l + 10, 150, 550, 550, 190)


@glyph("þ")
def _(g):
    return g.v(g.l, DESC, ASC, "l") + _round(g, x0=g.l)


@glyph("ð")
def _(g):
    x = g.RR - 2 - g.w / 2
    stem = curve([(x, 250), ((x, 470), (440, 650), (230, ASC))], g.w)
    return g.o(g.RL + 2, -O, g.RR - 2, 476) + stem + g.s([(216, 580), (470, 706)], "bb", g.n * 0.8)


@glyph("µ", "μ")
def _(g):
    return g.get("u") + g.v(g.l, DESC, 240, "l")


# --- Accents: drawn over a lowercase letter; build.py lifts them for capitals ---------------------------------------

MARKS = {}


def mark(name):
    def register(fn):
        MARKS[name] = fn
        return fn
    return register


@mark("grave")
def _(g):
    return g.s([(206, 780), (340, 624)], "bb", g.n)


@mark("acute")
def _(g):
    return mirror(MARKS["grave"](g))


@mark("circumflex")
def _(g):
    return g.s([(166, 626), (C, 776), (434, 626)], "bb", g.n * 0.92)


@mark("caron")
def _(g):
    return MARKS["circumflex"](g).flipped(cy=701)


@mark("tilde")
def _(g):
    return curve([(150, 650), ((196, 760), (262, 750), (C, 700)), ((338, 650), (404, 640), (450, 750))], g.n * 0.9)


@mark("dieresis")
def _(g):
    r = g.w * 0.66
    return blob(190, 706, r) + blob(410, 706, r)


@mark("ring")
def _(g):
    return ring(C - 96, 608, C + 96, 800, g.n * 0.72, g.n * 0.72)


@mark("macron")
def _(g):
    return g.h(160, 440, 700)


@mark("cedilla")
def _(g):
    n = g.n * 0.72
    return g.v(C, -70, 6, w=n) + ring(C - 90, -212, C + 90, -44, n, n, -140, 90)


@glyph("¨")
def _(g):
    return MARKS["dieresis"](g)


@glyph("¯")
def _(g):
    return MARKS["macron"](g)


@glyph("¸")
def _(g):
    return MARKS["cedilla"](g)


@glyph("˜")
def _(g):
    return MARKS["tilde"](g)


@glyph("ˆ")
def _(g):
    return MARKS["circumflex"](g)


# base letters for each accent, and the characters they make
ACCENTS = {
    "grave": ("AEIOUaeiou", "ÀÈÌÒÙàèìòù"),
    "acute": ("AEIOUYaeiouy", "ÁÉÍÓÚÝáéíóúý"),
    "circumflex": ("AEIOUaeiou", "ÂÊÎÔÛâêîôû"),
    "tilde": ("ANOano", "ÃÑÕãñõ"),
    "dieresis": ("AEIOUYaeiouy", "ÄËÏÖÜŸäëïöüÿ"),
    "ring": ("Aa", "Åå"),
    "caron": ("SZsz", "ŠŽšž"),
    "cedilla": ("Cc", "Çç"),
}


def composed(g, base, name):
    letter = _dotless_i(g) if base == "i" else g.get(base)
    m = MARKS[name](g)
    if base.isupper() and name != "cedilla":
        m = m.moved(dy=CAP - XH)
    return letter + m


# --- Small raised letters ---------------------------------------------------------------------------------------

def _small(ch, height):
    """A letter or figure at three fifths of its size, drawn from a heavier weight so its strokes don't go thin."""
    def draw(g):
        return Kit(round(g.w * 1.3)).get(ch).scaled(0.6, 0.6, C, 0).moved(dy=CAP - height * 0.6)
    return draw


for _ch, _base, _height in (("ª", "a", XH), ("º", "o", XH), ("¹", "1", CAP), ("²", "2", CAP), ("³", "3", CAP)):
    GLYPHS[_ch] = _small(_base, _height)


# --- Arrows -------------------------------------------------------------------------------------------------------

def _arrow(g, length=230, head=170):
    """An arrow pointing right through the centre of the cell."""
    tip = C + length
    shaft = g.h(C - length, tip - g.t * 0.6, AXIS)
    return shaft + g.s([(tip - head, AXIS + head), (tip, AXIS), (tip - head, AXIS - head)], "bb", g.t)


for _ch, _deg in (("→", 0), ("↑", 90), ("←", 180), ("↓", 270)):
    GLYPHS[_ch] = (lambda deg: lambda g: turned(_arrow(g), deg))(_deg)
for _ch, _deg in (("↗", 45), ("↖", 135), ("↙", 225), ("↘", 315)):
    GLYPHS[_ch] = (lambda deg: lambda g: turned(_arrow(g, 270, 190), deg))(_deg)


@glyph("↔")
def _(g):
    right = clip(_arrow(g, 262, 150), x0=C)
    return right + mirror(right)


@glyph("↕")
def _(g):
    right = clip(_arrow(g, 330, 160), x0=C)
    return turned(right + mirror(right), 90)


@glyph("⇄")
def _(g):
    one = _arrow(g, 240, 120)
    return one.moved(dy=140) + mirror(one).moved(dy=-140)


@glyph("↻")
def _(g):
    r, end = 215, math.radians(78)
    arc = ring(C - r, AXIS - r, C + r, AXIS + r, g.t, g.t, 78, 345)
    m = r - g.t / 2
    px, py = C + m * math.cos(end), AXIS + m * math.sin(end)
    ax, ay = math.sin(end), -math.cos(end)  # the way the arrow points: clockwise from the end of the arc
    nx, ny = math.cos(end), math.sin(end)
    k = 104
    head = polygon([(px + nx * k - ax * 20, py + ny * k - ay * 20), (px - nx * k - ax * 20, py - ny * k - ay * 20), (px + ax * 150, py + ay * 150)])
    return arc + head


@glyph("↺")
def _(g):
    return mirror(g.get("↻"))


# --- Shapes -------------------------------------------------------------------------------------------------------

@glyph("●")
def _(g):
    return blob(C, AXIS, 236)


@glyph("○")
def _(g):
    return ring(C - 236, AXIS - 236, C + 236, AXIS + 236, g.t, g.t)


@glyph("◎")
def _(g):
    return g.get("○") + blob(C, AXIS, 96)


@glyph("■")
def _(g):
    return rect(C - 220, AXIS - 220, C + 220, AXIS + 220)


@glyph("□")
def _(g):
    return g.get("■") - rect(C - 220 + g.t, AXIS - 220 + g.t, C + 220 - g.t, AXIS + 220 - g.t)


@glyph("▤")
def _(g):
    bars = sum(g.h(C - 220, C + 220, AXIS + dy, t=round(g.t * 0.7)) for dy in (-88, 0, 88))
    return g.get("□") + bars


@glyph("◆")
def _(g):
    return polygon([(C, AXIS - 270), (C + 240, AXIS), (C, AXIS + 270), (C - 240, AXIS)])


@glyph("◇")
def _(g):
    k = g.t * 1.45
    return g.get("◆") - polygon([(C, AXIS - 270 + k), (C + 240 - k * 0.89, AXIS), (C, AXIS + 270 - k), (C - 240 + k * 0.89, AXIS)])


def _triangle(size):
    return polygon([(C - size, AXIS - size * 0.86), (C + size, AXIS - size * 0.86), (C, AXIS + size * 0.86)])


for _ch, _deg, _size in (("▲", 0, 250), ("▼", 180, 250), ("▶", -90, 250), ("◀", 90, 250),
                         ("▴", 0, 150), ("▾", 180, 150), ("▸", -90, 150), ("◂", 90, 150)):
    GLYPHS[_ch] = (lambda deg, size: lambda g: turned(_triangle(size), deg))(_deg, _size)


@glyph("△")
def _(g):
    k = g.t
    inner = polygon([(C - 250 + k * 1.75, AXIS - 215 + k), (C + 250 - k * 1.75, AXIS - 215 + k), (C, AXIS + 215 - k * 2)])
    return _triangle(250) - inner


@glyph("▽")
def _(g):
    return turned(g.get("△"), 180)
