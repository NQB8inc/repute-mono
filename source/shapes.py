"""The drawing kit for Repute Mono: strokes, rings and curves that glyphs.py combines into letters.

Every letter is a union of a few simple shapes. A Shape wraps a skia-pathops path, so shapes add (`a + b`), subtract
(`a - b`) and intersect (`a & b`) exactly, curves included. Nothing here knows about any particular letter.
"""
import math

from pathops import Path, PathOp, op

K = 0.5523  # handle length that makes a cubic quarter arc circular


class Shape:
    def __init__(self, path=None):
        self.path = path or Path()

    def _op(self, other, kind):
        return Shape(op(self.path, other.path, kind, fix_winding=True, keep_starting_points=False))

    def __add__(self, other):
        return self._op(other, PathOp.UNION)

    def __radd__(self, other):  # lets sum() start from 0
        return self if other == 0 else self.__add__(other)

    def __sub__(self, other):
        return self._op(other, PathOp.DIFFERENCE)

    def __and__(self, other):
        return self._op(other, PathOp.INTERSECTION)

    def moved(self, dx=0, dy=0):
        return self.map(lambda x, y: (x + dx, y + dy))

    def flipped(self, cx=None, cy=None):
        """Mirrors across the vertical line x=cx, the horizontal line y=cy, or both (a half turn)."""
        return self.map(lambda x, y: (2 * cx - x if cx is not None else x, 2 * cy - y if cy is not None else y))

    def scaled(self, sx, sy=None, ox=0, oy=0):
        sy = sx if sy is None else sy
        return self.map(lambda x, y: (ox + (x - ox) * sx, oy + (y - oy) * sy))

    def slanted(self, k, oy=0):
        return self.map(lambda x, y: (x + (y - oy) * k, y))

    def map(self, f):
        out = Path()
        pen = out.getPen()
        for verb, pts in self.path.segments:
            pts = [f(*p) for p in pts]
            if verb == "moveTo":
                pen.moveTo(*pts)
            elif verb == "lineTo":
                pen.lineTo(*pts)
            elif verb == "curveTo":
                pen.curveTo(*pts)
            elif verb == "qCurveTo":
                pen.qCurveTo(*pts)
            elif verb == "closePath":
                pen.closePath()
            elif verb == "endPath":
                pen.endPath()
        # A mirror turns every contour inside out; a union with nothing puts the winding right again.
        return Shape(out) + Shape()


def polygon(points):
    s = Shape()
    pen = s.path.getPen()
    pen.moveTo(points[0])
    for p in points[1:]:
        pen.lineTo(p)
    pen.closePath()
    return s


def rect(x0, y0, x1, y1):
    return polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def blob(cx, cy, rx, ry=None, k=K):
    """A filled ellipse. A larger k squares it off."""
    ry = rx if ry is None else ry
    s = Shape()
    pen = s.path.getPen()
    pen.moveTo((cx + rx, cy))
    pen.curveTo((cx + rx, cy + k * ry), (cx + k * rx, cy + ry), (cx, cy + ry))
    pen.curveTo((cx - k * rx, cy + ry), (cx - rx, cy + k * ry), (cx - rx, cy))
    pen.curveTo((cx - rx, cy - k * ry), (cx - k * rx, cy - ry), (cx, cy - ry))
    pen.curveTo((cx + k * rx, cy - ry), (cx + rx, cy - k * ry), (cx + rx, cy))
    pen.closePath()
    return s


def wedge(cx, cy, a0, a1, reach=4000):
    """The pie slice from angle a0 anticlockwise to a1, in degrees, centred on (cx, cy)."""
    pts = [(cx, cy)]
    steps = max(2, int(abs(a1 - a0) // 30) + 2)
    for i in range(steps):
        a = math.radians(a0 + (a1 - a0) * i / (steps - 1))
        pts.append((cx + reach * math.cos(a), cy + reach * math.sin(a)))
    return polygon(pts)


def ring(x0, y0, x1, y1, tx, ty, a0=None, a1=None, k=K):
    """An elliptical stroke whose outside fits the box, tx thick at the sides and ty at the top and bottom. With a0
    and a1 it is only the arc from angle a0 anticlockwise to a1, and each end is cut square to the stroke."""
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    s = blob(cx, cy, rx, ry, k) - blob(cx, cy, rx - tx, ry - ty, k)
    if a0 is None:
        return s
    gap = 360 - (a1 - a0)
    s = s & wedge(cx, cy, a0 - min(20, gap / 2), a1 + min(20, gap / 2))
    mx, my = rx - tx / 2, ry - ty / 2  # the middle of the stroke
    for a, away in ((a0, -1), (a1, 1)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        r = 1 / math.hypot(ca / mx, sa / my)
        px, py = cx + r * ca, cy + r * sa
        nx, ny = _unit((0, 0), (r * ca / mx ** 2, r * sa / my ** 2))  # square to the stroke, pointing out
        dx, dy = -ny * away, nx * away  # along the stroke, past its end
        far = 4000
        beyond = polygon([(px + nx * far, py + ny * far), (px - nx * far, py - ny * far),
                          (px - nx * far + dx * far, py - ny * far + dy * far), (px + nx * far + dx * far, py + ny * far + dy * far)])
        reach = min(60, gap / 2 + 1)
        s = s - (beyond & (wedge(cx, cy, a - 25, a + reach) if away > 0 else wedge(cx, cy, a - reach, a + 25)))
    return s


def _cut_line(p, d, cut):
    """The line an end is cut along: a point on it and its direction."""
    if cut == "h":
        return p, (1, 0)
    if cut == "v":
        return p, (0, 1)
    return p, (-d[1], d[0])


def _meet(p, d, q, e):
    """Where the line through p along d meets the line through q along e."""
    den = d[0] * e[1] - d[1] * e[0]
    if abs(den) < 1e-9:
        return None
    t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
    return p[0] + d[0] * t, p[1] + d[1] * t


def stroke(points, w, cuts="bb", limit=3.0):
    """A straight-sided stroke w wide along the points, with sharp corners. Each end is cut square to the stroke
    (b), level (h) or upright (v), and the end point sits on that cut. A corner sharper than `limit` stroke widths
    long is flattened."""
    dirs = []
    for a, b in zip(points, points[1:]):
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        dirs.append(((b[0] - a[0]) / length, (b[1] - a[1]) / length))
    left, right = [], []
    for side, out in ((1, left), (-1, right)):
        offset = [(-d[1] * side * w / 2, d[0] * side * w / 2) for d in dirs]
        first = (points[0][0] + offset[0][0], points[0][1] + offset[0][1])
        out.append(_meet(first, dirs[0], *_cut_line(points[0], dirs[0], cuts[0])))
        for i in range(1, len(dirs)):
            a = (points[i][0] + offset[i - 1][0], points[i][1] + offset[i - 1][1])
            b = (points[i][0] + offset[i][0], points[i][1] + offset[i][1])
            corner = _meet(a, dirs[i - 1], b, dirs[i])
            if corner is None or math.hypot(corner[0] - points[i][0], corner[1] - points[i][1]) > limit * w:
                out.extend([a, b])
            else:
                out.append(corner)
        last = (points[-1][0] + offset[-1][0], points[-1][1] + offset[-1][1])
        out.append(_meet(last, dirs[-1], *_cut_line(points[-1], dirs[-1], cuts[1])))
    return polygon(left + right[::-1]) + Shape()


def pointed(tips, w, cuts="hh"):
    """A stroke through sharp corners, given by where each point should land. The first and last points are the ends
    of the stroke; the ones between are the tips of the corners, on the outside of the bend."""
    pts = [tuple(p) for p in tips]
    for _ in range(6):
        for i in range(1, len(pts) - 1):
            a, b = _unit(pts[i], pts[i - 1]), _unit(pts[i], pts[i + 1])
            out = (-(a[0] + b[0]), -(a[1] + b[1]))
            length = math.hypot(*out) or 1
            half = math.acos(max(-1, min(1, a[0] * b[0] + a[1] * b[1]))) / 2
            reach = (w / 2) / math.sin(half)
            pts[i] = (tips[i][0] - out[0] / length * reach, tips[i][1] - out[1] / length * reach)
    return stroke(pts, w, cuts, limit=50)


def _split(c, t=0.5):
    p0, p1, p2, p3 = c
    mid = lambda a, b: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    a, b, d = mid(p0, p1), mid(p1, p2), mid(p2, p3)
    e, f = mid(a, b), mid(b, d)
    g = mid(e, f)
    return (p0, a, e, g), (g, f, d, p3)


def _unit(a, b):
    length = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
    return (b[0] - a[0]) / length, (b[1] - a[1]) / length


def curve(path, w, taper=None):
    """A stroke w wide along a smooth path: a start point, then either a point (a straight run) or three points (a
    cubic curve). Each side is the path pushed out by half the width, piece by piece, which stays true as long as no
    piece turns far, so every curve is first cut in four. Ends are cut square."""
    pieces, at = [], path[0]
    for step in path[1:]:
        if len(step) == 2 and not isinstance(step[0], tuple):
            third = lambda t: (at[0] + (step[0] - at[0]) * t, at[1] + (step[1] - at[1]) * t)
            pieces.append((at, third(1 / 3), third(2 / 3), step))
            at = step
        else:
            whole = (at, *step)
            a, b = _split(whole)
            pieces.extend([*_split(a), *_split(b)])
            at = step[2]
    sides = {1: [], -1: []}
    for side, out in sides.items():
        for p0, p1, p2, p3 in pieces:
            d0 = _unit(p0, p1) if p0 != p1 else _unit(p0, p2)
            d3 = _unit(p2, p3) if p2 != p3 else _unit(p1, p3)
            h = side * w / 2
            q0 = (p0[0] - d0[1] * h, p0[1] + d0[0] * h)
            q3 = (p3[0] - d3[1] * h, p3[1] + d3[0] * h)
            chord = math.hypot(p3[0] - p0[0], p3[1] - p0[1]) or 1
            s = math.hypot(q3[0] - q0[0], q3[1] - q0[1]) / chord
            q1 = (q0[0] + (p1[0] - p0[0]) * s, q0[1] + (p1[1] - p0[1]) * s)
            q2 = (q3[0] + (p2[0] - p3[0]) * s, q3[1] + (p2[1] - p3[1]) * s)
            out.append((q0, q1, q2, q3))
    s = Shape()
    pen = s.path.getPen()
    pen.moveTo(sides[1][0][0])
    for _, q1, q2, q3 in sides[1]:
        pen.curveTo(q1, q2, q3)
    pen.lineTo(sides[-1][-1][3])
    for q0, q1, q2, _ in reversed(sides[-1]):
        pen.curveTo(q2, q1, q0)
    pen.closePath()
    return s + Shape()
