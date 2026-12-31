"""Toy-sized sets for five-unit actors. The floor is y=0 and the open side faces +Z."""

from math import pi, sqrt

from stage import box, cylinder, group, oval, soft

CREAM = "#fff3d9"
GLASS = "#86d6ef"
GOLD = "#ffc441"
WOOD = "#95543c"


def _tree(x, z, scale=1):
    with group(pos=(x, 0, z), scale=scale):
        cylinder((0, 2.55, 0), (.95, 5.1, .95), WOOD)
        for side in (-1, 1):
            with group(pos=(side * .72, 4.4, 0), rot=(0, 0, -side * .65)):
                cylinder((0, 0, 0), (.46, 2.55, .46), WOOD)
        oval((0, 7.35, -.3), (5.6, 6.4, 5.4), "#68c347")
        oval((-1.95, 6.2, .15), (3.9, 4.2, 4.3), "#37aa57")
        oval((1.75, 6.38, .48), (4.35, 4.75, 4.1), "#83d549")


def _window(w, h):
    box((0, 0, 0), (w + .5, h + .5, .32), CREAM)
    box((0, 0, .18), (w, h, .11), GLASS)
    box((0, -.25 * h, .25), (w, h * .5, .05), "#5da4d7")
    box((0, 0, .3), (.16, h, .1), CREAM)
    box((0, 0, .3), (w, .16, .12), CREAM)
    soft((0, -h / 2 - .25, .22), (w + .88, .28, .68), CREAM)


def _house(x, z, siding, roof, door):
    with group(pos=(x, 0, z)):
        box((0, 3.5, -3.5), (10, 7, 7), siding)
        box((0, .38, -3.5), (10.22, .76, 7.16), CREAM)
        # A diagonal square fills the gable. Its bottom half sits inside the house.
        with group(pos=(0, 7, -3.5), rot=(0, 0, pi / 4)):
            box((0, 0, 0), (5 * sqrt(2), 5 * sqrt(2), 6.98), siding)
        for side in (-1, 1):
            box((side * 4.88, 3.5, .04), (.3, 7, .25), CREAM)
            with group(pos=(side * 2.6, 9.45, -3.5), rot=(0, 0, -side * pi / 4)):
                box((0, 0, 0), (8.16, .45, 8.22), CREAM)
                soft((0, .45, 0), (8.34, .67, 8.5), roof)
        box((-3.2, 9.05, -4.8), (1.2, 3.5, 1.1), "#b55942")
        soft((-3.2, 10.84, -4.8), (1.52, .4, 1.42), CREAM)
        oval((0, 8.68, .04), (1.92, 1.92, .34), CREAM)
        oval((0, 8.68, .16), (1.49, 1.49, .25), GLASS)
        with group(pos=(-2.1, 3.8, .12)):
            _window(3.3, 3)
        soft((-2.1, 1.62, .48), (3.62, .66, .9), roof)
        for i in (-1, 0, 1):
            oval((-2.1 + i, 2.03, .58), (1.24, .75, .87), "#44ae56")
            oval((-2.1 + i, 2.29, .94), (.42, .42, .32), GOLD if i else "#ff6083")
        box((2.1, 3.23, .12), (3.4, 6.06, .38), CREAM)
        soft((2.1, 3.06, .35), (2.88, 5.78, .26), door)
        box((2.1, 4.42, .5), (2.12, 1.86, .1), CREAM)
        box((2.1, 4.42, .56), (1.84, 1.58, .08), GLASS)
        oval((3.1, 2.68, .61), (.38, .38, .38), GOLD)
        soft((2.1, .16, .85), (3.9, .32, 1.65), "#e7c5a8")
        box((2.1, .016, (-6 - z) / 2), (3.4, .06, -6 - z), "#ffdfbe")


def _fence(left, right):
    for y in (.45, 1.12):
        box(((left + right) / 2, y, -7.18), (right - left, .2, .18), "#f6dfc5")
    n = round((right - left) / .88)
    for i in range(n + 1):
        x = left + (right - left) * i / n
        box((x, .77, -7), (.55, 1.54, .18), CREAM)
        with group(pos=(x, 1.54, -7), rot=(0, 0, pi / 4)):
            box((0, 0, 0), (.387, .387, .17), CREAM)


def street():
    """Paved square with a mailbox and two paths. Aim toward the houses at -Z."""
    box((0, -.23, -36), (120, .46, 60), "#80cf57")
    box((0, -.28, .5), (56, .52, 13), "#cab7ad")
    for i in range(-4, 5):
        for j in range(-1, 2):
            box((6 * i, -.1, .5 + j * 4.32), (5.955, .2, 4.275), "#ebdace")
    # The grass strip separates the pavement from the fence.
    box((0, -.35, 15), (90, .66, 16), "#697895")
    for x in range(-24, 25, 6):
        box((x, -.015, 10), (3.5, .025, .2), CREAM)
    for x, z, h in [(-28, -39, 18), (-7, -44, 22), (18, -40, 19), (34, -35, 17)]:
        oval((x, 0, z), (34, h, 23), "#59b885")
    for x, y, z in [(-19, 16, -32), (5, 18, -41), (24, 13, -27)]:
        oval((x, y, z), (12, 3.3, 4), "#fffdf5")
        oval((x + 1, y + 1, z), (6.8, 5.2, 5), "#fffdf5")
    _house(-5.9, -12, "#ffcc71", "#e65545", "#168f91")
    _house(7.6, -14, "#6adad2", "#4358a1", "#ff8448")
    for a, b in [(-17, -5.75), (-1.85, 7.75), (11.65, 18)]:
        _fence(a, b)
    _tree(1, -19, 1.28)
    _tree(-12, -9, 1.1)
    _tree(14, -10, 1.3)
    for x in (-13, -10, -8, -.6, 1.6, 5.6, 7, 13):
        oval((x, .82, -8.5), (3.15, 2.35, 2.4), "#38ae65")
    # Mailbox with a raised flag and a brass latch.
    with group(pos=(3.65, 0, -6.84)):
        box((0, 1.02, 0), (.28, 2.04, .3), WOOD)
        soft((0, 2.28, 0), (1.33, 1.12, 1.1), "#254780")
        soft((0, 2.28, .55), (1.16, .95, .14), "#497dd1")
        box((0, 2.57, .65), (.43, .12, .12), GOLD)
        box((.71, 2.81, .1), (.13, 1.17, .12), "#e63945")
        box((.96, 3.31, .1), (.55, .36, .12), "#e63945")


def _sofa():
    with group(pos=(.4, 0, -8.12)):
        for x in (-3.32, 3.32):
            box((x, .3, .95), (.5, .6, .52), WOOD)
            soft((x, 1.54, 0), (1.12, 2.18, 3.4), "#cf5160")
        soft((0, .88, 0), (7.1, .95, 3.3), "#ce485c")
        for side in (-1, 1):
            soft((1.4 * side, 1.42, .38), (2.78, .75, 2.54), "#ff8575")
            soft((1.4 * side, 2.3, -1.04), (2.78, 2.68, 1.16), "#f86868")
            with group(pos=(2.02 * side, 2.47, -.2), rot=(-.2, 0, -.2 * side)):
                soft((0, 0, 0), (1.46, 1.44, .65), GOLD if side == 1 else "#71dfce")


def _plant(x, z):
    with group(pos=(x, 0, z)):
        cylinder((0, .7, 0), (1.62, 1.4, 1.62), "#f58e58")
        cylinder((0, 1.4, 0), (1.9, .36, 1.9), CREAM)
        for i in range(-2, 3):
            with group(pos=(0, 1.4, 0), rot=(0, 0, i * .45)):
                oval((0, 1.36, i * .17), (.88, 3.06, .61), "#279c69" if i % 2 else "#62c65b")


def room():
    """Open-front apartment. Keep the camera in front of the sofa, looking toward -Z."""
    box((0, 7, -10.25), (27, 14, .5), "#8ddad6")
    box((0, .43, -9.9), (27, .86, .26), CREAM)
    for side in (-1, 1):
        box((13.5 * side, 7, -1.5), (.5, 14, 18), "#6ec6ce")
        box((13.2 * side, .43, -1.5), (.26, .86, 18), CREAM)
    box((0, -.37, 8), (28, .5, 36), "#b67b56")
    for i in range(18):
        box((0, -.14, -9 + i * 2), (27, .26, 1.978), "#edbb82" if i % 2 else "#efc08d")
    # Flat woven rug, flush with the actors' feet.
    cylinder((0, -.032, 0), (13.6, .052, 9.6), "#3582a6")
    cylinder((0, -.02, 0), (12.8, .04, 8.8), "#6ccad6")
    with group(pos=(-5.5, 6.6, -9.76)):
        _window(5.4, 5.6)
        for side in (-1, 1):
            soft((side * 2.92, -.17, .45), (1.15, 6.84, .55), GOLD)
            soft((side * 2.92, -1, .5), (1.24, .44, .61), "#f28646")
        soft((0, 3.3, .52), (7.67, .2, .2), WOOD)
    # Tiny framed seaside landscape.
    with group(pos=(2.15, 6.86, -9.78)):
        box((0, 0, 0), (5.2, 3.84, .28), WOOD)
        box((0, 0, .16), (4.86, 3.5, .1), CREAM)
        box((0, 0, .24), (4.32, 2.96, .1), "#ffb07e")
        oval((.77, .33, .3), (1.55, 1.55, .1), "#fff092")
        box((0, -.96, .37), (4.32, 1.04, .08), "#387baf")
        oval((-.68, -.56, .42), (2.9, 1.08, .08), "#317e77")
    _sofa()
    _plant(-7.3, -7.66)
    _plant(9.6, -8)
    with group(pos=(5.74, 0, -7.63)):
        cylinder((0, .13, 0), (1.86, .26, 1.86), WOOD)
        cylinder((0, 2.66, 0), (.18, 5.32, .18), WOOD)
        oval((0, 4.98, 0), (.96, .96, .96), "#fff6bc")
        cylinder((0, 5.83, 0), (2.43, 1.83, 2.43), GOLD)
        cylinder((0, 4.96, 0), (2.49, .22, 2.49), CREAM)
