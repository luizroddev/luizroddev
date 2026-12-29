"""A tiny pixel canvas that writes SVG. One logical pixel is one unit; nothing is drawn off the grid."""
import unicodedata

# Classic 5x7 bitmap font, one byte per column, bit 0 on top, starting at the space character.
_FONT = """
0000000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649562050 0008070300 001C224100
0041221C00 2A1C7F1C2A 08083E0808 0080703000 0808080808 0000606000 2010080402 3E5149453E 00427F4000
7249494946 2141494D33 1814127F10 2745454539 3C4A494931 4121110907 3649494936 464949291E 0000140000
0040340000 0008142241 1414141414 0041221408 0201590906 3E415D594E 7C1211127C 7F49494936 3E41414122
7F4141413E 7F49494941 7F09090901 3E41415173 7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040
7F021C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E 7F09192946 2649494932 03017F0103 3F4040403F
1F2040201F 3F4038403F 6314081463 0304780403 6159494D43 007F414141 0204081020 004141417F 0402010204
4040404040 0003070800 2054547840 7F28444438 3844444428 384444287F 3854545418 00087E0902 0C5252523E
7F08040478 00447D4000 2040443D00 7F10284400 00417F4000 7C04780478 7C08040478 3844444438 7C14141408
081414187C 7C08040408 4854545424 04043F4424 3C4040207C 1C2040201C 3C4030403C 4428102844 0C5050503C
4464544C44 0008364100 0000770000 0041360800 0201020402
""".split()


# The 5x7 font squeezes these above the baseline. Here they get real descenders, two rows below it.
_TAILS = {
    "g": [0x38, 0x144, 0x144, 0x144, 0xFC], "j": [0x100, 0xFD], "p": [0x1FC, 0x44, 0x44, 0x44, 0x38],
    "q": [0x38, 0x44, 0x44, 0x44, 0x1FC], "y": [0x3C, 0x140, 0x140, 0x140, 0xFC], ",": [0x80, 0x60],
}


def glyph(ch):
    ch = unicodedata.normalize("NFKD", ch)[0]  # there are no accents in the font
    if ch in _TAILS:
        return _TAILS[ch]
    code = ord(ch) - 32
    if ch == " " or not 0 <= code < len(_FONT):
        return [0, 0, 0]
    cols = list(bytes.fromhex(_FONT[code]))
    while cols and not cols[0]:
        cols.pop(0)
    while cols and not cols[-1]:
        cols.pop()
    return cols


def text_width(s, scale=1):
    return (sum(len(glyph(c)) + 1 for c in s) - 1) * scale


class Canvas:
    """Pixels hold colour names. A theme turns the names into hex values when the SVG is written."""

    def __init__(self, w, h):
        self.w, self.h, self.px = w, h, {}

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.dot(i, j, c)

    def frame(self, x, y, w, h, c):
        self.rect(x, y, w, 1, c)
        self.rect(x, y + h - 1, w, 1, c)
        self.rect(x, y, 1, h, c)
        self.rect(x + w - 1, y, 1, h, c)

    def sprite(self, x, y, rows, key):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in key:
                    self.dot(x + i, y + j, key[ch])

    def text(self, x, y, s, c, scale=1):
        for ch in s:
            cols = glyph(ch)
            for i, bits in enumerate(cols):
                for j in range(9):
                    if bits >> j & 1:
                        self.rect(x + i * scale, y + j * scale, scale, scale, c)
            x += (len(cols) + 1) * scale
        return x

    def round_corners(self):
        """Cut the corners in steps, so the card itself is pixel art too."""
        for d, n in enumerate((4, 2, 1, 1)):
            for i in range(n):
                for x in (i, self.w - 1 - i):
                    for y in (d, self.h - 1 - d):
                        self.px.pop((x, y), None)

    def paths(self, theme):
        """Merge the pixels of each colour into rectangles: runs along x, then equal runs down y."""
        runs = {}
        for y in range(self.h):
            x = 0
            while x < self.w:
                c = self.px.get((x, y))
                if c is None or theme[c] is None:
                    x += 1
                    continue
                start = x
                while x < self.w and (x, y) in self.px and theme[self.px[x, y]] == theme[c]:
                    x += 1
                runs.setdefault(theme[c], {}).setdefault((start, x - start), []).append(y)
        out = []
        for colour, spans in runs.items():
            d = []
            for (x, w), ys in spans.items():
                top = prev = ys[0]
                for y in ys[1:] + [None]:
                    if y is not None and y == prev + 1:
                        prev = y
                        continue
                    d.append(f"M{x} {top}h{w}v{prev - top + 1}h-{w}z")
                    top = prev = y
            out.append(f'<path fill="{colour}" d="{"".join(d)}"/>')
        return "".join(out)


CSS = (
    ".a{animation:f .5s steps(1) infinite}.b{opacity:0;animation:g .5s steps(1) infinite}"
    "@keyframes f{0%,100%{opacity:1}50%{opacity:0}}@keyframes g{0%,100%{opacity:0}50%{opacity:1}}"
)


def svg(body, css, w, h, title, scale=3):
    """Without motion, the picture is the finished one: the board solved and the creature at the end."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * scale}" height="{h * scale}" '
        f'shape-rendering="crispEdges" role="img"><title>{title}</title><style>{CSS}{css}'
        f"@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>\n"
    )
