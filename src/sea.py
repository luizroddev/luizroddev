"""What lives in the water: the dolphin, waves, a boat, kelp, fish and bubbles."""
import math

from pixel import Canvas

W = 280


def art(drawing):
    return drawing.split()


# ---------------------------------------------------------------- the dolphin

SIDE = 29  # it turns around the middle of a square canvas, so every quarter turn stays on the grid
DOLPHIN = [art("""
__________##_______________
__________####_____________
________##########_________
#_____###############______
##__##################_____
#######################____
_#####_##########..####____
##______#########..#######_
#________##################
___________#########......_
_____________##_########___
____________###____________
___________##______________
"""), art("""
__________##_______________
__________####_____________
________##########_________
______###############______
____##################_____
___####################____
#_#####_#########..####____
#####___#########..#######_
####_____##################
##_________#########......_
#____________##_########___
_____________###___________
______________##___________
""")]
EYE, SMILE = (18, 7), [(20.5 + i, 9.5) for i in range(6)]


def pose(rows, angle=0):
    """The dolphin on its square, turned by any angle and drawn again pixel by pixel."""
    turn = math.radians(angle)
    cos, sin = math.cos(turn), math.sin(turn)
    middle, left, top = SIDE / 2, (SIDE - 27) / 2, (SIDE - 13) / 2
    c = Canvas(SIDE, SIDE)

    def solid(x, y):
        dx, dy = x - middle, y - middle
        i, j = math.floor(dx * cos + dy * sin + middle - left), math.floor(dy * cos - dx * sin + middle - top)
        return 0 <= j < 13 and 0 <= i < 27 and rows[j][i] != "_"

    def part(x, y):  # which part of the dolphin ended up here
        dx, dy = x + .5 - middle, y + .5 - middle
        i, j = math.floor(dx * cos + dy * sin + middle - left), math.floor(dy * cos - dx * sin + middle - top)
        if i >= 9 and (j == 9 or j == 8 and i <= 19 or j >= 10 and i >= 16):
            return "belly"
        return "back" if j <= 3 else "skin"

    def place(i, j):
        dx, dy = i + left - middle, j + top - middle
        return dx * cos - dy * sin + middle, dx * sin + dy * cos + middle

    at = [(k + .5) / 4 for k in range(4)]
    body = [(x, y) for x in range(SIDE) for y in range(SIDE) if sum(solid(x + a, y + b) for a in at for b in at) >= 8]
    for x, y in body:
        c.rect(x - 1, y - 1, 3, 3, "halo")
    for x, y in body:
        c.dot(x, y, part(x, y))
    x, y = place(*EYE)
    c.rect(round(x) - 1, round(y) - 1, 2, 2, "eye")
    for spot in SMILE:
        x, y = place(*spot)
        c.dot(math.floor(x), math.floor(y), "eye")
    return c


def cross(cls, x, y, wide, seconds, drawing):
    """Something that leaves on the right and comes back in from the left. Without motion it stays at x."""
    out, back = W - x, x + wide
    turn = 100 * out / (out + back)
    css = (f".{cls}{{animation:{cls} {seconds}s infinite}}"
           f"@keyframes {cls}{{0%{{transform:none;animation-timing-function:steps({out})}}"
           f"{turn:.2f}%{{transform:translateX({out}px);animation-timing-function:step-end}}"
           f"{turn + .01:.2f}%{{transform:translateX(-{back}px);animation-timing-function:steps({back})}}"
           "100%{transform:none}}")
    return f'<g transform="translate({x} {y})"><g class="{cls}">{drawing}</g></g>', css


def swim(theme, x, y):
    """The dolphin crossing the picture, up and down as it goes, with its nose where it is heading."""
    steps, reach, seconds = 20, 6, 4.4
    heights = [round(-reach * math.cos(2 * math.pi * k / steps)) for k in range(steps)]
    css = f".z{{animation:z {seconds}s step-end infinite}}@keyframes z{{" + "".join(
        f"{100 * k // steps}%{{transform:translateY({up}px)}}" for k, up in enumerate(heights)) + "}"
    poses = ""
    for name, angle, spans in (("n", 0, ((0, 10), (40, 60), (90, 100))), ("r", 30, ((10, 40),)), ("e", -30, ((60, 90),))):
        frames = {0: 0} | {edge: on for a, z in spans for edge, on in ((a, 1), (z, 0))}
        css += (f".{name}{{opacity:{int(not angle)};animation:{name} {seconds}s step-end infinite}}@keyframes {name}{{"
                + "".join(f"{at}%{{opacity:{on}}}" for at, on in sorted(frames.items()) if at < 100) + "}")
        beats = "".join(f'<g class="{cls}">{pose(rows, angle).paths(theme)}</g>' for cls, rows in zip("ab", DOLPHIN))
        poses += f'<g class="{name}">{beats}</g>'
    drawing, more = cross("x", x, y - SIDE // 2, SIDE, 24, f'<g class="z">{poses}</g>')
    return drawing, css + more


def leap(theme, x0, x1, water):
    """Out of the water at x0 and back in before x1, once every eight seconds. Without motion it stays in the air."""
    middle, reach, height = (x0 + x1) / 2, min((x1 - x0) / 2 - 7, 27), 31
    steps, begin, end = 22, 20, 42
    angles = [-90, -60, -30, 0, 30, 60, 90]
    shown = {a: [] for a in angles}
    path = []
    for k in range(steps + 1):
        t = 2.5 * k / steps - 1.25
        x, y = round(middle + reach * t) + .5, round(water + 5 - height * (1 - t * t)) + .5
        slope = math.degrees(math.atan2(2 * height * t, reach))
        shown[min(angles, key=lambda a: abs(a - slope))].append(k)
        path.append(f"translate({x:g}px,{y:g}px)")
    when = [begin + (end - begin) * k / steps for k in range(steps + 2)]
    css = f".l{{transform:{path[steps // 2]};animation:l 8s step-end infinite}}@keyframes l{{0%{{transform:{path[0]}}}" + "".join(
        f"{at:.1f}%{{transform:{p}}}" for at, p in zip(when, path)) + "}"
    poses = ""
    for n, (angle, ks) in enumerate(shown.items()):
        if not ks:
            continue
        css += (f".l{n}{{opacity:{int(angle == 0)};animation:l{n} 8s step-end infinite}}@keyframes l{n}{{0%{{opacity:0}}"
                f"{when[ks[0]]:.1f}%{{opacity:1}}{when[ks[-1] + 1]:.1f}%{{opacity:0}}}}")
        drawing = pose(DOLPHIN[0 if angle <= 0 else 1], angle).paths(theme)
        poses += f'<g class="l{n}"><g transform="translate(-{SIDE / 2} -{SIDE / 2})">{drawing}</g></g>'
    splashes = ""
    for n, (x, k) in enumerate(((middle - reach, 1), (middle + reach, steps - 3))):
        c = Canvas(W, water + 2)
        for dx, dy in ((-9, 4), (-7, 8), (-4, 5), (0, 3), (4, 6), (7, 9), (9, 4), (-11, 1), (11, 1)):
            c.rect(round(x) + dx, water - dy, 1, 2, "foam")
        css += (f".s{n}{{opacity:0;animation:s{n} 8s step-end infinite}}@keyframes s{n}{{0%{{opacity:0}}"
                f"{when[k]:.1f}%{{opacity:1}}{when[k] + 5:.1f}%{{opacity:0}}}}")
        splashes += f'<g class="s{n}">{c.paths(theme)}</g>'
    air = f'<clipPath id="o"><path d="M0 0h{W}v{water + 2}H0z"/></clipPath>'
    return f'{air}<g clip-path="url(#o)"><g class="l">{poses}</g></g>{splashes}', css


# ---------------------------------------------------------------- the water

WAVE = (1, 0, 0, 1, 2, 2, 2, 2)
CSS = (
    ".v{animation:v 3.2s steps(8) infinite}@keyframes v{to{transform:translateX(-8px)}}"
    ".y{animation:y 3.2s step-end infinite}@keyframes y{0%{transform:none}50%{transform:translateY(1px)}}"
)


def waves(theme, y, w=W):
    """The surface. It hides whatever is just below it, so that a boat sits in the water."""
    c = Canvas(w + 8, y + 8)
    for x in range(w + 8):
        top = y + WAVE[x % 8]
        c.rect(x, top, 1, y + 6 - top, "water0")
        c.dot(x, top, "foam")
    return f'<g class="v">{c.paths(theme)}</g>'


def depth(y, top, bottom):
    """The water gets darker in three steps, with a few stripes where one step meets the next."""
    level = max(0, 3 * (y - top) / (bottom - top))
    return f"water{min(int(level) + (level % 1 > 0.75 and y % 2 == 0), 2)}"


def glints(c, y, h, rnd):
    """Short lines of light, fewer of them as the water gets deeper."""
    for j in range(0, h, 2):
        for _ in range(max(1, 9 - j // 2)):
            c.rect(rnd.randrange(-4, W), y + j, rnd.choice((2, 3, 4, 7)), 1, "glint")


HULL = art("""
##____________________##
###..................###
########################
#......................#
########################
_######################_
__####################__
___##################___
""")
CHEST = art("""
############
#..........#
#....##....#
#####..#####
#....##....#
#..........#
#..........#
""")


CARGO = {"#": "chestline", ".": "chest"}


def boat(theme, x, water, cargo, dx, key):
    """A boat with something in it, going up and down with the waves."""
    c = Canvas(26, 40)
    base = 40 - len(HULL)
    for j, row in enumerate(cargo):
        for i, ch in enumerate(row):
            if "creeper" in key.values() and ch in key:
                c.rect(dx + i, base + 1 - len(cargo) + j, 3, 3, "rim")
    c.sprite(dx + 1, base + 2 - len(cargo), cargo, key)
    c.rect(1, base + 2, 24, 4, "paper")
    c.sprite(1, base, HULL, {"#": "wood", ".": "plank"})
    return f'<g transform="translate({x} {water - 38})"><g class="y">{c.paths(theme)}</g></g>'


SMALL_HULL = art("""
##..............##
##################
#................#
##################
_################_
__##############__
""")
CRATE = art("""
#####
#...#
#.#.#
#...#
#####
""")
MOST = 9  # crates that fit on the deck
FLAGS = [art("""
###_
####
##__
"""), art("""
_###
####
__##
""")]


def freight(theme, crates, title):
    """A small boat with a crate for each pull request that was merged. The newest one is blue."""
    c, crates = Canvas(24, 24), min(crates, MOST)
    for n in range(crates):
        layer, row = divmod(n, 3)
        x = 5 + 4 * row + 2 * (3 - min(3, crates - 3 * layer))
        c.sprite(x, 10 - 4 * layer, CRATE, {"#": "chestline", ".": "foam" if n == crates - 1 else "chest"})
    c.rect(19, 0, 1, 15, "wood")
    c.sprite(3, 14, SMALL_HULL, {"#": "wood", ".": "plank"})
    body = c.paths(theme)
    for key, rows in zip("ab", FLAGS):
        flag = Canvas(24, 24)
        flag.sprite(20, 1, rows, {"#": "foam"})
        body += f'<g class="{key}">{flag.paths(theme)}</g>'
    return f'<g class="y">{body}</g>{waves(theme, 19, 24)}', CSS, 24, 24, title


SWAY = (0, 0, 1, 2, 2, 2, 1, 0)


def kelp(c, x, bottom, height):
    """A ribbon that waves its way up, with a shorter one next to it."""
    for dx, tall, late, colour in ((0, height, 0, "kelp"), (4, height * 3 // 5, 3, "kelp2")):
        for j in range(tall):
            left = x + dx + SWAY[(j + late) % 8] - 1
            c.rect(left, bottom - 1 - j, 2 if j < tall - 2 else 1, 1, colour)


FISH = art("""
#___###__
##_###.##
_########
##_######
#___###__
""")
FRY = art("""
#_###_
###.##
#_###_
""")


def fish(c, x, y, rows):
    c.rect(x - 1, y - 1, len(rows[0]) + 2, len(rows) + 2, "water0")
    c.sprite(x, y, rows, {"#": "fish", ".": "fisheye"} if rows is FISH else {"#": "fry", ".": "fryeye"})


def school(theme, x, y):
    """A big fish and four small ones."""
    c = Canvas(48, 14)
    fish(c, 34, 4, FISH)
    for dx, dy in ((22, 1), (24, 9), (12, 5), (2, 9)):
        fish(c, dx, dy, FRY)
    return cross("j", x, y, 48, 50, c.paths(theme))


def bubbles(c, x, y, rnd, around):
    """A few rings on their way up."""
    c.frame(x, y, 4, 4, "bubble")
    for corner in ((0, 0), (3, 0), (0, 3), (3, 3)):
        c.dot(x + corner[0], y + corner[1], around(y + corner[1]))
    c.dot(x + rnd.choice((5, 6)), y - 3, "bubble")
    c.dot(x + rnd.choice((1, 2)), y - 6, "bubble")
