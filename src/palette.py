"""What each thing is painted with: black, white and a touch of blue, once for each GitHub theme.

The drawings name things, not colours. The light theme is not the dark one turned inside out: a dark eye has to stay dark
and the sea has to look wet, so it says more than which things are blue. None leaves a thing out.
"rim" is the outline that only pale things on a pale page need.
"""
INK = """ink back skin belly foam glint bubble kelp kelp2 fish fry stone sand shore grass wood chestline name heart level
xp xpframe star moon sun cloudline dirtdot edge leaf trunk creeper
bridgebg mapbg chestbg zipbg route start zipdot fold""".split()
PAPER = """paper halo eye fisheye fryeye water0 water1 water2 rock plank chest shine tick crater cloud dirt leafgap bark
face bridge bridgewater map lid zip""".split()


def palette(ink, paper, **colours):
    base = {**dict.fromkeys(INK, ink), **dict.fromkeys(PAPER, paper), "rim": None}
    assert set(colours) <= set(base), set(colours) - set(base)
    return base | colours


BLUE = "#5cc8f5"
DARK = palette(
    "#ffffff", "#0d1117",  # GitHub's own black, so the pictures have no visible box
    **dict.fromkeys("back skin belly foam glint bubble name heart level xp".split(), BLUE),
)
BLUE, GREY = "#0a78c2", "#8c959f"
LIGHT = palette(
    "#1f2328", "#ffffff",  # the colour of GitHub's text, softer than black
    **dict.fromkeys("foam bubble name heart level xp".split(), BLUE),
    halo="#0b2f4a", back="#1d86cf", skin="#45aaea", belly="#ffffff", eye="#0b2f4a",
    water0="#e4f4fd", water1="#d2ecfb", water2="#bfe3f8", glint="#8fcbef",
    fryeye="#1f2328", sand="#ffffff", stone=GREY, dirtdot=GREY, cloudline=GREY, kelp2="#57606a",
    creeper="#ffffff", face="#1f2328", rim="#1f2328",
)
