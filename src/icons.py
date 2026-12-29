"""One block per project, 24 x 24: a solid tile with the drawing cut out of it. The names are in palette.py."""
from pixel import Canvas

SIZE = 24


def tile(colour):
    c = Canvas(SIZE, SIZE)
    c.rect(0, 0, SIZE, SIZE, colour)
    for x in (0, SIZE - 1):
        for y in (0, SIZE - 1):
            c.dot(x, y, "paper")
    return c


def bridge(c):
    """A suspension bridge: Dart on one side, Swift on the other."""
    c.rect(1, 15, 22, 2, "bridge")
    for x in (6, 16):
        c.rect(x, 5, 2, 15, "bridge")
    for i, y in enumerate((8, 10, 11, 12, 12, 11, 10, 8)):
        c.dot(8 + i, y, "bridge")
    for i, y in enumerate((8, 9, 11, 12, 13)):
        c.dot(5 - i, y, "bridge")
        c.dot(18 + i, y, "bridge")
    for x in (10, 13, 3, 20):
        c.rect(x, 12 if x in (10, 13) else 12, 1, 3, "bridge")
    for x, w in ((2, 3), (9, 2), (12, 3), (19, 3)):
        c.rect(x, 20, w, 1, "bridgewater")


def journey(c):
    """A folded map with a route that ends on an X."""
    for i in range(3):
        c.rect(3 + 6 * i, 4 + i % 2, 6, 15, "map")
    for x in (8, 14):
        for y in range(6, 19, 2):
            c.dot(x, y, "fold")
    c.rect(4, 14, 3, 3, "start")
    c.dot(5, 15, "map")
    for x, y in ((8, 14), (10, 12), (11, 10), (13, 9)):
        c.rect(x, y, 2, 1, "route")
    for i in range(4):
        c.dot(16 + i, 6 + i, "route")
        c.dot(19 - i, 6 + i, "route")


def chest(c):
    """A closed chest, for a project that has no drawing of its own."""
    c.rect(3, 6, 18, 13, "lid")
    c.rect(3, 11, 18, 1, "chestbg")
    c.rect(9, 9, 6, 6, "chestbg")
    c.rect(10, 10, 4, 4, "lid")
    c.rect(11, 11, 2, 2, "chestbg")


def puzzle(c):
    """A Zip: one line through every square, from the first dot to the last."""
    for x in (3, 10, 17):
        c.rect(x, 3, 4, 18, "zip")
    c.rect(3, 17, 11, 4, "zip")
    c.rect(10, 3, 11, 4, "zip")
    c.rect(4, 4, 2, 2, "zipdot")
    c.rect(18, 18, 2, 2, "zipdot")


ICONS = {"bridge": (bridge, "bridgebg"), "journey": (journey, "mapbg"), "chest": (chest, "chestbg"), "puzzle": (puzzle, "zipbg")}


def icon(theme, name, title):
    draw, colour = ICONS[name]
    c = tile(colour)
    draw(c)
    return c.paths(theme), "", SIZE, SIZE, title
