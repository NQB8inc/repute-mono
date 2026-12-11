#!/usr/bin/env python3
"""Builds Repute Mono from the drawings in glyphs.py and grid.py.

    python3 source/build.py

Needs fonttools, brotli and skia-pathops (pip install fonttools brotli skia-pathops). Writes a TTF, an OTF and a
WOFF2 for each weight into fonts/. Inside the Repute repository it also refreshes the copies the website serves.

Every weight comes from the same drawings: a letter is a few strokes, and a weight is how wide the strokes are (see
WEIGHTS). The overlapping strokes are merged into clean outlines before they are written.

Repute Mono is released under the SIL Open Font License 1.1 (OFL.txt).
"""
import json
import os
import sys
import zipfile
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glyphs  # noqa: E402
import grid  # noqa: E402,F401  (adds box drawing, blocks and braille to glyphs.GLYPHS)
from glyphs import ACCENTS, BOTTOM, CAP, GLYPHS, TOP, W, XH, Kit, composed  # noqa: E402
from shapes import rect  # noqa: E402

FAMILY = "Repute Mono"
VERSION = "1.000"
# Style name, weight class and the width of an upright stroke, in font units.
WEIGHTS = (("Regular", 400, 74), ("Medium", 500, 90), ("Bold", 700, 122))
UPM = 1000
# A fixed build date, so the same drawings always produce the same bytes.
os.environ.setdefault("SOURCE_DATE_EPOCH", "1767225600")
PKG = Path(__file__).resolve().parents[1]
COPYRIGHT = (PKG / "OFL.txt").read_text().splitlines()[0]  # the licence file holds the copyright line
NOTDEF = ".notdef"
CELL = rect(0, -3000, W, 3000)


def characters():
    """Every character the font draws, in code point order."""
    made = set(GLYPHS) | {ch for _, made in ACCENTS.values() for ch in made}
    return sorted(made | {" "})


def shape_of(kit, ch):
    if ch == " ":
        return None
    for name, (bases, made) in ACCENTS.items():
        if ch in made:
            return composed(kit, bases[made.index(ch)], name)
    return kit.get(ch) & CELL  # nothing may reach into the next character


def contours(shape):
    """A shape as closed contours on whole units, outer ones anticlockwise, with specks dropped."""
    if shape is None:
        return []
    rec = RecordingPen()
    shape.path.draw(rec)
    out, current = [], []
    for verb, pts in rec.value:
        pts = tuple((round(x), round(y)) for x, y in pts)
        if verb == "moveTo":
            current = [(verb, pts)]
        elif verb in ("closePath", "endPath"):
            if len(current) > 2:
                out.append(current + [("closePath", ())])
            current = []
        elif not (verb == "lineTo" and current and current[-1][1] and current[-1][1][-1] == pts[0]):
            current.append((verb, pts))
    kept, total = [], 0
    for c in out:
        pen = AreaPen()
        replay(c, pen)
        if abs(pen.value) >= 40:
            kept.append(c)
            total += pen.value
    if total < 0:
        kept = [reverse(c) for c in kept]
    return kept


def replay(contour, pen):
    for verb, pts in contour:
        getattr(pen, verb)(*pts)


def reverse(contour):
    rec = RecordingPen()
    replay(contour, ReverseContourPen(rec))
    return rec.value


def name_of(ch):
    return "space" if ch == " " else f"uni{ord(ch):04X}"


def outlines(stroke_width):
    """Every glyph of one weight, as contours, keyed by glyph name."""
    kit = Kit(stroke_width)
    out = {NOTDEF: contours(rect(70, 0, 530, CAP) - rect(70 + kit.t, kit.t, 530 - kit.t, CAP - kit.t))}
    for ch in characters():
        out[name_of(ch)] = contours(shape_of(kit, ch))
    return out, kit


def make(style, weight, stroke_width, cff, drawn=None):
    drawn, kit = drawn or outlines(stroke_width)
    chars = characters()
    order = [NOTDEF] + [name_of(c) for c in chars]
    cmap = {ord(c): name_of(c) for c in chars}
    cmap[0x00A0] = "space"  # no-break space
    cmap[0x00AD] = name_of("-")  # soft hyphen
    ps = f"{FAMILY.replace(' ', '')}-{style}"
    full = FAMILY if style == "Regular" else f"{FAMILY} {style}"
    # Regular and Bold are one family to old software; any other weight is its own family there.
    linked = style in ("Regular", "Bold")

    fb = FontBuilder(UPM, isTTF=not cff)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    if cff:
        strings = {}
        for name in order:
            pen = T2CharStringPen(W, None)
            for c in drawn[name]:
                replay(c, pen)
            strings[name] = pen.getCharString()
        fb.setupCFF(ps, {"FullName": full, "FamilyName": FAMILY, "Weight": style, "isFixedPitch": True}, strings, {})
    else:
        made = {}
        for name in order:
            pen = TTGlyphPen(None)
            quad = Cu2QuPen(pen, 1.0)
            for c in drawn[name]:
                replay(reverse(c), quad)  # TrueType outlines wind the other way from PostScript ones
            made[name] = pen.glyph()
        fb.setupGlyf(made)
    fb.setupHorizontalMetrics({name: (W, 0) for name in order})
    if not cff:  # left side bearings come from the outlines
        glyf, hmtx = fb.font["glyf"], fb.font["hmtx"]
        for name in order:
            g = glyf[name]
            g.recalcBounds(glyf)
            hmtx[name] = (W, g.xMin if g.numberOfContours else 0)
    fb.setupHorizontalHeader(ascent=TOP, descent=BOTTOM, lineGap=0)
    names = {
        "familyName": FAMILY if linked else full,
        "styleName": style if linked else "Regular",
        "uniqueFontIdentifier": f"{full} {VERSION}",
        "fullName": full,
        "psName": ps,
        "version": f"Version {VERSION}",
        "copyright": COPYRIGHT,
        "manufacturer": "Repute",
        "designer": "Repute",
        "vendorURL": "https://joinrepute.com",
        "designerURL": "https://joinrepute.com/font",
        "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org",
        "licenseInfoURL": "https://openfontlicense.org",
    }
    if not linked:
        names["typographicFamily"], names["typographicSubfamily"] = FAMILY, style
    fb.setupNameTable(names)
    fb.setupOS2(
        version=4, usWeightClass=weight, xAvgCharWidth=W,
        sTypoAscender=TOP, sTypoDescender=BOTTOM, sTypoLineGap=0, usWinAscent=TOP, usWinDescent=-BOTTOM,
        sxHeight=XH, sCapHeight=CAP, achVendID="RPTE", fsType=0,
        fsSelection=(0x20 if style == "Bold" else 0x40) | 0x80,  # bold or regular, and: use the typographic line
        ySubscriptXSize=390, ySubscriptYSize=420, ySubscriptYOffset=80,
        ySuperscriptXSize=390, ySuperscriptYSize=420, ySuperscriptYOffset=280,
        yStrikeoutSize=kit.t, yStrikeoutPosition=300,
    )
    panose = fb.font["OS/2"].panose
    panose.bFamilyType, panose.bProportion = 2, 9  # Latin text, monospaced
    fb.setupPost(isFixedPitch=1, underlinePosition=-140, underlineThickness=kit.t)
    head = fb.font["head"]
    head.fontRevision = float(VERSION)
    head.macStyle = 1 if style == "Bold" else 0
    if not cff:
        gasp = fb.font["gasp"] = newTable("gasp")
        gasp.gaspRange = {0xFFFF: 0x000A}  # smooth at every size; the outlines carry no hinting
    return fb.font


def files(style):
    base = f"{FAMILY.replace(' ', '')}-{style}"
    return [f"{base}.ttf", f"{base}.otf", f"{base}.woff2"]


def build():
    out = PKG / "fonts"
    out.mkdir(exist_ok=True)
    for style, weight, stroke_width in WEIGHTS:
        drawn = outlines(stroke_width)
        ttf, otf, woff2 = (out / f for f in files(style))
        make(style, weight, stroke_width, cff=False, drawn=drawn).save(ttf)
        make(style, weight, stroke_width, cff=True, drawn=drawn).save(otf)
        web = TTFont(ttf)
        web.flavor = "woff2"
        web.save(woff2)
        for f in (ttf, otf, woff2):
            print(f"{f.name}: {f.stat().st_size} bytes")
    chars = characters()
    print(f"{len(chars)} characters, {len(WEIGHTS)} weights")

    site = PKG.parents[1] / "repute"
    if (site / "public").is_dir():
        publish(site, out, chars)


def publish(site: Path, out: Path, chars):
    """Refreshes the website's copies: the web fonts it loads, the downloads on /font and the character list there."""
    public = site / "public/fonts"
    for style, weight, _ in WEIGHTS:
        (public / f"repute-mono-{weight}.woff2").write_bytes((out / files(style)[2]).read_bytes())
    packed = [out / f for style, _, _ in WEIGHTS for f in files(style)] + [PKG / "OFL.txt"]
    with zipfile.ZipFile(public / "ReputeMono.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in packed:
            info = zipfile.ZipInfo(f"ReputeMono/{f.name}", date_time=(2026, 1, 1, 0, 0, 0))  # fixed date: same bytes every build
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, f.read_bytes())
    shown = "".join(c for c in chars if c != " ")
    (site / "src/font-chars.ts").write_text(
        "// Written by fonts/repute-mono/source/build.py. Do not edit by hand.\n"
        f"export const FONT_VERSION = {json.dumps(VERSION)};\n"
        f"export const FONT_COUNT = {len(chars)};\n"
        "/** Every character Repute Mono draws but the space, in code point order. */\n"
        f"export const FONT_CHARS = {json.dumps(shown, ensure_ascii=True)};\n"
    )
    print(f"website copies refreshed in {site}")


if __name__ == "__main__":
    build()
