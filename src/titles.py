"""Project names in heavy letters, half under water. One picture per word, so that a long name can wrap on a phone."""
import re

from pixel import Canvas, glyph
from sea import CSS, WAVE

HEIGHT = 10
# M and W would clog if they were just made heavier, and the separators would be too long
HEAVY = {
    "M": [0x7F, 0x7F, 0x06, 0x0C, 0x06, 0x7F, 0x7F], "W": [0x3F, 0x7F, 0x30, 0x18, 0x30, 0x7F, 0x3F],
    "m": [0x7C, 0x7C, 0x04, 0x7C, 0x7C, 0x04, 0x7C, 0x78], "w": [0x3C, 0x7C, 0x40, 0x7C, 0x7C, 0x40, 0x7C, 0x3C],
    "-": [0x08] * 4, "_": [0x40] * 4,
}


def words(name):
    return re.findall(r"[^ _-]+[ _-]?", name)


def columns(text):
    """Each letter as columns of bits, with every stroke two pixels wide, and a gap after it."""
    out = []
    for ch in text:
        thin = glyph(ch)
        out += HEAVY.get(ch) or [a | b for a, b in zip([*thin, 0], [0, *thin])]
        out.append(0)
    return out


def word(theme, text, start, title):
    """`start` is where the word begins in the whole name: the wave goes on from one word to the next."""
    cols = columns(text)
    w = len(cols)
    dry, wet = Canvas(w, HEIGHT), Canvas(w, HEIGHT)
    for x, bits in enumerate(cols):
        for y in range(HEIGHT):
            if bits >> y & 1:
                dry.dot(x, y, "ink")
                wet.dot(x, y, "foam")
    air = "".join(f"M{x} 0h1v{4 + (WAVE[(start + x) % 8] > 0)}h-1z" for x in range(w + 8))
    body = (f'{wet.paths(theme)}<mask id="a" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{HEIGHT}">'
            f'<path class="v" fill="#fff" d="{air}"/></mask><g mask="url(#a)">{dry.paths(theme)}</g>')
    return body, CSS, w, HEIGHT, title
