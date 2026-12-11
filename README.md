# Repute Mono

A free, open source monospace font. Three weights, 694 characters, and web fonts of about 14 KB each.

![Repute Mono specimen](specimen.png)

Try it and download it at [joinrepute.com/font](https://joinrepute.com/font).

The capitals take their shapes from Greek and Roman inscriptions, where letters were cut into stone on a grid, one
letter to a cell: the first monospace. A, M, N, V and W end in sharp points, and the middle dot (`·`) is the small
triangle that separated words.

## What you get

- Regular (400), Medium (500) and Bold (700)
- Basic Latin and the accented letters of Western European languages
- Greek capitals
- All of box drawing (`─ │ ┌ ╭ ═ ╬`), block elements (`▁▂▃▄▅▆▇█ ░▒▓`) and braille (`⠋⠙⠹`), for terminal
  interfaces, charts and spinners
- Arrows, check and cross marks, and common maths and currency signs
- A dotted zero, and `l`, `1` and `I` that can't be confused
- TTF, OTF and WOFF2 files in [`fonts/`](fonts)

## Use it on the web

Install the package:

```bash
npm install repute-mono
```

Import the stylesheet, then use the family:

```css
@import "repute-mono";

code {
  font-family: "Repute Mono", monospace;
  line-height: 1.32; /* box drawing joins from row to row at this line height */
}
```

Or host the WOFF2 files yourself and declare each weight:

```css
@font-face {
  font-family: "Repute Mono";
  src: url("/fonts/ReputeMono-Regular.woff2") format("woff2");
  font-weight: 400;
  font-display: swap;
}
```

## Use it in a terminal or editor

Install the TTF or OTF files from [`fonts/`](fonts) like any other font, then choose Repute Mono in your terminal or
editor settings.

## Build it yourself

No letter is drawn by hand in a font editor. Each one is a short Python function in
[`source/glyphs.py`](source/glyphs.py) that joins a few strokes, and each weight is the same drawings with a wider
stroke:

```python
@glyph("H")
def _(g):
    return g.v(g.l, 0, CAP, "l") + g.v(g.r, 0, CAP, "r") + g.h(g.l, g.r, 362)
```

Box drawing, blocks and braille are built by rule in [`source/grid.py`](source/grid.py). Edit a drawing, then
rebuild:

```bash
pip install fonttools brotli skia-pathops pillow
python3 source/build.py       # fonts/ReputeMono-*.ttf, .otf and .woff2
python3 source/specimen.py    # specimen.png
python3 source/check.py       # the committed files match the drawings
```

## Licence

Repute Mono is licensed under the [SIL Open Font License 1.1](OFL.txt). You can use it for free in personal and
commercial work, embed it, bundle it with software and modify it. Modified versions must stay under the same licence,
and the font files cannot be sold on their own.

Made by [Repute](https://joinrepute.com), which shows what AI tells buyers about your company, and fixes it.
