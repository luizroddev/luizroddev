"""The two pictures in the README. They still read in one bit, so shades are made of dots; palette.py has the colours."""
import math
import random

import sea
from palette import DARK
from pixel import Canvas, text_width

W = 280


def art(drawing):
    return drawing.split()


# ---------------------------------------------------------------- the opening


def stone(c, x, y, w, h, rnd):
    """Short dashes, denser towards the bottom of each block, with a crack around it."""
    for j in range(h - 1):
        i = rnd.randrange(3)
        while i < w - 1:
            run = rnd.choice((1, 2, 2, 3, 4))
            c.rect(x + i, y + j, min(run, w - 1 - i), 1, "stone")
            i += run + rnd.choice((1, 2, 2, 3) if j < h - 4 else (1, 1, 2))


HEART = art("""
_##_##_
#######
#######
#######
_#####_
__###__
___#___
""")


def status(theme, level, progress, title):
    """Hearts and an experience bar. One level per year since 2012; the bar is how much of this year is gone."""
    h = 19
    c = Canvas(W, h)
    c.rect(0, 0, W, h, "paper")
    for i in range(10):
        c.sprite(5 + 8 * i, 2, HEART, {"#": "heart"})
        c.dot(6 + 8 * i, 3, "shine")
    label = f"level {level}"
    c.text(W - 5 - text_width(label), 2, label, "level")
    c.frame(5, 12, 270, 5, "xpframe")
    c.rect(6, 13, round(268 * progress), 3, "xp")
    for x in range(20, 275, 15):
        c.rect(x, 13, 1, 3, "tick")
    return c.paths(theme), "", W, h, title


def opening(theme, chat, title):
    """Open sea: a dolphin, a school of fish and a boat, over what I have to say."""
    rnd = random.Random(2012)
    surface, floor = 16, 86
    h = floor + 20 + 12 * len(chat)
    c = Canvas(W, h)
    c.rect(0, 0, W, h, "paper")

    def water(y):  # the fish stay above the first step
        return sea.depth(y, 30, floor)

    for y in range(surface + 6, floor):
        c.rect(0, y, W, 1, water(y))
    sea.glints(c, surface + 9, 11, rnd)

    ledges = Canvas(W, h)
    x, step = 0, 1
    while x < W:  # the sea floor goes up and down one block at a time
        wide, top = rnd.randrange(34, 66), floor - 5 * step
        c.rect(x, top, wide, floor + 10 - top, "rock")
        stone(c, x, top + 3, wide + 1, floor + 8 - top, rnd)
        c.rect(x, top, wide, 3, "sand")
        c.rect(x, top, wide, 1, "shore")
        for i in range(x, x + wide):
            c.rect(i, top + 3, 1, rnd.choice((0, 0, 1, 2)), "sand")
            if rnd.random() < 0.16:
                up = rnd.choice((1, 2, 3))
                c.rect(i, top - up, 1, up, "kelp")
        at = x + rnd.randrange(3, 9)
        while at < x + wide - 7:
            sea.kelp(c, at, top, rnd.randrange(8, 27))
            at += rnd.choice((8, 10, 13, 24, 31))
        x, last = x + wide, step
        step = rnd.choice([s for s in (step - 1, step + 1) if 0 <= s <= 2])
        ledges.rect(x - (step < last), floor - 5 * max(step, last), 1, 5, "rim")
    for x, y in ((38, 62), (171, 58), (252, 48)):
        sea.bubbles(c, x, y, rnd, water)
    for i, line in enumerate(chat):
        who, said = line.split(" ", 1)
        y = floor + 21 + 12 * i
        c.text(c.text(5, y, who + " ", "name"), y, said, "ink")

    caret = Canvas(W, h)
    caret.rect(5 + text_width(chat[-1]) + 3, h - 5, 5, 1, "ink")
    school, css = sea.school(theme, 128, 26)
    dolphin, more = sea.swim(theme, 74, 53)
    body = (c.paths(theme) + ledges.paths(theme) + school + dolphin + sea.boat(theme, 196, surface, sea.CHEST, 7, sea.CARGO)
            + sea.waves(theme, surface) + f'<g class="k">{caret.paths(theme)}</g>')
    return body, sea.CSS + css + more + ".k{animation:f 1s steps(1) infinite}", W, h, title


# ---------------------------------------------------------------- the year

CREEPER = art("""
##########
##########
##..##..##
##..##..##
####..####
###....###
###....###
###.##.###
##########
__######__
__######__
__######__
__######__
__######__
""")
TREE = art("""
_____#####_____
___###.#.###___
__#.#.#.#.#.#__
_##.##.#.##.##_
_#.#.#.#.#.#.#_
##.#.#.##.#.###
#.#.##.#.#.#.##
##.#.#.#.######
_####.#.######_
___#########___
______#.#______
______#.#______
______#.##_____
_____##.##_____
""")


def tree(c, x, bottom):
    c.sprite(x, bottom - len(TREE), TREE[:10], {"#": "leaf", ".": "leafgap"})
    c.sprite(x, bottom - 4, TREE[10:], {"#": "trunk", ".": "bark"})


def block_size(weeks):
    """How many contributions one block stands for, so that the highest week is about twelve blocks."""
    return max(1, math.ceil(max(weeks) / 12 / 50)) * 50


def sky(c, night, rnd):
    c.rect(0, 0, W, c.h, "paper")
    if night:  # a square moon with craters, and stars
        c.rect(14, 8, 15, 15, "moon")
        for x, y, side in ((17, 11, 3), (23, 15, 2), (18, 18, 2)):
            c.rect(x, y, side, side, "crater")
        for _ in range(34):
            c.dot(rnd.randrange(34, W - 4), rnd.randrange(3, 46), "star")
    else:  # a square sun
        c.frame(17, 11, 9, 9, "sun")
        for x, y, w, h in ((21, 7, 1, 3), (21, 21, 1, 3), (13, 15, 3, 1), (27, 15, 3, 1)):
            c.rect(x, y, w, h, "sun")
        for x, y in ((15, 9), (27, 9), (15, 21), (27, 21)):
            c.dot(x, y, "sun")
    for x, y, w in ((58, 12, 34), (72, 8, 14), (118, 24, 26)):
        c.rect(x, y, w, 5, "cloud")
        c.frame(x, y, w, 5, "cloudline")
    c.rect(73, 12, 12, 1, "cloud")


def runs(level, wanted):
    """Stretches of the same height as (start, end), the widest first."""
    edges = [0, *(x for x in range(1, W) if level[x] != level[x - 1]), W]
    return sorted(((a, b) for a, b in zip(edges, edges[1:]) if wanted(level[a])), key=lambda r: r[0] - r[1])


def year(theme, weeks, title):
    """The year as islands, one column of blocks per week. The quiet weeks are under water."""
    rnd = random.Random(2012)
    b, top = 5, 16
    ground = top + 12 * b + b
    bed = ground + 22
    h = bed + 10
    blocks = [round(n / block_size(weeks)) for n in weeks]
    n = len(weeks)
    left = (W - n * b) // 2
    back, c = Canvas(W, h), Canvas(W, h)
    sky(back, theme is DARK, rnd)
    back.rect(0, bed, W, h - bed, "rock")
    back.rect(0, ground + 6, W, bed - ground - 6, "water0")
    for y in (ground + 10, *range(ground + 12, bed)):
        back.rect(0, y, W, 1, "water1")

    level = [blocks[min(max((x - left) // b, 0), n - 1)] if left <= x < left + n * b else 0 for x in range(W)]
    sea.glints(c, ground + 7, 11, rnd)
    for x in range(W):
        if not level[x]:
            c.rect(x, bed - 1, 1, 2 + (rnd.random() < 0.4), "sand")
            c.dot(x, bed - 1, "shore")
            continue
        y = ground - level[x] * b
        c.rect(x, y, 1, bed - y, "dirt")
        c.rect(x, y, 1, 2 + (rnd.random() < 0.4), "grass")
        for j in range(y + 3, bed):  # dirt
            if (x * 2 + j * 3) % 7 == 0 or rnd.random() < 0.06:
                c.dot(x, j, "dirtdot")
        for a in (x - 1, x + 1):  # the side of a step
            if 0 <= a < W and level[a] < level[x]:
                c.rect(x, y, 1, (level[x] - level[a]) * b if level[a] else bed - y, "edge")
                c.rect(x, y, 1, 2, "grass")
    stone(c, 0, bed, W + 1, 11, rnd)

    k = weeks.index(max(weeks))
    label = f"{weeks[k]:,}"
    x = min(max(left + k * b + 2 - text_width(label) // 2, 5), W - 5 - text_width(label))
    c.text(x, ground - blocks[k] * b - 11, label, "ink")

    for a, z in runs(level, lambda height: height > 0):  # a tree on every island with room for one
        x = (a + z) // 2 - 7
        if z - a >= 2 * b and max(level[max(x, 0):x + 15]) == level[a]:
            tree(c, x, ground - level[a] * b)
    open_sea = runs(level, lambda height: height == 0)
    for a, z in open_sea:
        for x in range(a + 5, z - 6, 9):
            if rnd.random() < 0.6:
                sea.kelp(c, x + rnd.randrange(3), bed - 1, rnd.randrange(4, 10))
    body, css = "", sea.CSS
    if len(open_sea) > 1 and open_sea[1][1] - open_sea[1][0] >= 32:
        a, z = open_sea[1]
        body += sea.boat(theme, (a + z) // 2 - 13, ground, CREEPER, 7, {"#": "creeper", ".": "face"})
    body += sea.waves(theme, ground) + c.paths(theme)
    a, z = open_sea[0] if open_sea else (0, 0)
    if z - a >= 40:
        jump, more = sea.leap(theme, a, z, ground)
        body, css = body + jump, css + more
    return back.paths(theme) + body, css, W, h, title
