"""Project names in heavy letters, half under water. One picture per word, so that a long name can wrap on a phone."""
import re

from pixel import Canvas, glyph, text_width
from sea import CSS, WAVE

HEIGHT = 10
# M and W would clog if they were just made heavier, and the separators would be too long
HEAVY = {
    "M": [0x7F, 0x7F, 0x06, 0x0C, 0x06, 0x7F, 0x7F], "W": [0x3F, 0x7F, 0x30, 0x18, 0x30, 0x7F, 0x3F],
    "m": [0x7C, 0x7C, 0x04, 0x7C, 0x7C, 0x04, 0x7C, 0x78], "w": [0x3C, 0x7C, 0x40, 0x7C, 0x7C, 0x40, 0x7C, 0x3C],
    "-": [0x08] * 4, "_": [0x40] * 4,
}


def words(name):
    """Very long words are cut too, and the cut only shows where the line has to break."""
    return [part for word in re.findall(r"[^ _-]+[ _-]?", name)
            for part in ([word[:8], word[8:]] if len(word) > 12 else [word])]


def columns(text):
    """Each letter as columns of bits, with every stroke two pixels wide, and a gap after it."""
    out = []
    for ch in text:
        thin = glyph(ch)
        out += HEAVY.get(ch) or [a | b for a, b in zip([*thin, 0], [0, *thin])]
        out.append(0)
    return out


def letters(theme, text, start=0, key="a"):
    """`start` is where the text begins in the whole name: the wave goes on from one word to the next."""
    cols = columns(text)
    w = len(cols)
    dry, wet = Canvas(w, HEIGHT), Canvas(w, HEIGHT)
    for x, bits in enumerate(cols):
        for y in range(HEIGHT):
            if bits >> y & 1:
                dry.dot(x, y, "ink")
                wet.dot(x, y, "foam")
    air = "".join(f"M{x} 0h1v{4 + (WAVE[(start + x) % 8] > 0)}h-1z" for x in range(w + 8))
    body = (f'{wet.paths(theme)}<mask id="{key}" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{HEIGHT}">'
            f'<path class="v" fill="#fff" d="{air}"/></mask><g mask="url(#{key})">{dry.paths(theme)}</g>')
    return body, w


def word(theme, text, start, title):
    body, w = letters(theme, text, start)
    return body, CSS, w, HEIGHT, title


STAR = """
___#___
___#___
#######
_#####_
__###__
_##_##_
_#___#_
""".split()


def stars(theme, count, title):
    text = f"{count / 1000:.{int(count < 10000)}f}k" if count >= 1000 else str(count)
    c = Canvas(13 + text_width(text), HEIGHT)
    c.sprite(3, 0, STAR, {"#": "heart"})
    c.text(13, 0, text, "ink")
    return c.paths(theme), "", c.w, HEIGHT, title


def heading(theme, text, title):
    """A line of thin letters between two short waves."""
    w = text_width(text)
    c = Canvas(w + 40, 9)
    for x in range(16):
        c.dot(x, 3 + WAVE[x % 8], "foam")
        c.dot(w + 24 + x, 3 + WAVE[x % 8], "foam")
    c.text(20, 0, text, "ink")
    return c.paths(theme), "", c.w, 9, title


CARD, LEFT = 133, 31  # two cards fit next to each other on a computer, and one on a phone


def card(theme, picture, name, title):
    """A project in less space: its picture, 24 x 24, and its name on one or two lines."""
    lines = [""]
    for part in words(name):
        if lines[-1] and len(columns(lines[-1] + part)) > CARD - LEFT:
            lines.append("")
        lines[-1] += part
    body = f'<svg width="24" height="24">{picture[0]}</svg>'  # cuts off the waves of a boat
    for n, line in enumerate(lines[:2]):
        y = 2 + 12 * n if len(lines) > 1 else 8
        body += f'<g transform="translate({LEFT} {y})">{letters(theme, line, 0, "ab"[n])[0]}</g>'
    return body, CSS, CARD, 26, title
