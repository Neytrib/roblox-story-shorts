"""Original toy cast. Place actor() in a stage group to move the whole character.

Poses: idle, walk, run, point, hold, wave, cheer, scared, kneel.
Faces: smile, happy, shock, angry, sad.
"""
from collections import namedtuple
from math import cos, sin, pi

from stage import group, box, soft, oval, cylinder


Palette = namedtuple("Palette", "scale skin blush hair lock coat trim pants")
STYLES = {
    "sky":    Palette(1.00, "#f6b688", "#f38c73", "#35212a", "#60362b", "#2255de", "#ffbd28", "#233154"),
    "cherry": Palette(0.98, "#ffca9b", "#fa8d7c", "#51212d", "#83352f", "#e53149", "#ffe5a3", "#422e54"),
    "mint":   Palette(0.86, "#b9744e", "#a55142", "#271823", "#41262a", "#13af81", "#c4ff80", "#163e47"),
}
INK, WHITE = "#241928", "#fffaf0"


def _stroke(x, y, z, width, height, angle, color):
    with group(pos=(x, y, z), rot=(0, 0, angle)):
        box((0, 0, 0), (width, height, .037), color)


def _face(p, face, talk, blink):
    """In the plane of the front of the head, with the eyes at eye level."""
    for s in (-1, 1):
        x = s * .305
        oval((s * .486, -.115, .007), (.202, .083, .034), p.blush)
        brow = {"angry": .43, "sad": -.41, "shock": .14}.get(face, -.07)
        level = {"angry": .184, "shock": .343}.get(face, .266)
        _stroke(x, level, .034, .268, .058, s * brow, p.hair)
        if blink or face == "happy":
            for k in (-1, 1):
                _stroke(x + k * .052, .027, .035, .129, .048, -k * (.46 if not blink else 0), INK)
        else:
            h = .329 if face == "shock" else .244
            oval((x, .023, .024), (.174, h, .079), INK)
            oval((x - .027, .023 + h * .19, .063), (.057, .063, .02), WHITE)
    if face in ("happy", "shock") or talk > .075:
        w = {"shock": .22, "happy": .432}.get(face, .313)
        h = {"shock": .258, "happy": .174}.get(face, .075) + talk * .127
        oval((0, -.256, .025), (w, h, .064), INK)
        oval((0, -.256 - h * .24, .053), (w * .61, h * .33, .021), "#f97579")
        if face == "happy":
            soft((0, -.256 + h * .217, .053), (w * .675, h * .265, .026), WHITE)
    else:
        curve = -1 if face in ("sad", "angry") else 1
        for i in range(-2, 3):
            _stroke(i * .071, -.259 + curve * (.012 * i * i - .024), .024,
                    .09, .048, curve * i * .307, INK)


def _head(style, p, face, talk, blink):
    soft((0, 0, 0), (1.535, 1.39, 1.34), p.skin)
    with group(pos=(0, 0, .67)):
        _face(p, face, talk, blink)
    soft((0, .136, -.406), (1.633, 1.236, .694), p.hair)
    soft((0, .626, -.02), (1.667, .432, 1.469), p.hair)
    for s in (-1, 1):
        soft((s * .75, .29, .24), (.167, .611, .86), p.hair)
    if style == "sky":
        for x, y, a in [(-.525, .57, .32), (-.087, .618, .24), (.394, .676, -.28)]:
            with group(pos=(x, y, .644), rot=(0, 0, a)):
                soft((0, 0, 0), (.571, .343, .341), p.lock)
        soft((0, .86, -.08), (1.732, .144, .291), p.trim)
        for s in (-1, 1):
            soft((s * .864, .435, -.08), (.135, .897, .263), p.trim)
            with group(pos=(s * .879, -.048, -.043), rot=(0, 0, -s * pi / 2)):
                cylinder((0, 0, 0), (.718, .249, .718), p.pants)
                cylinder((0, .143, 0), (.578, .121, .578), p.trim)
                cylinder((0, .215, 0), (.32, .04, .32), WHITE)
    elif style == "cherry":
        with group(pos=(.776, .651, -.582), rot=(0, 0, .348)):
            soft((.31, -.25, 0), (.709, 1.081, .695), p.lock)
            soft((.406, -.781, 0), (.53, .63, .524), p.hair)
            soft((-.011, .063, .064), (.328, .644, .727), p.coat)
        for s in (-1, 1):
            with group(pos=(s * .44, .611, .653), rot=(0, 0, -s * .258)):
                soft((0, 0, 0), (.841, .328, .305), p.lock)
            soft((s * .75, .041, .457), (.175, .881, .392), p.lock)
        for y in (.455, .577):
            _stroke(-.596, y, .81, .294, .062, .27, p.trim)
    else:
        for i in range(-2, 3):
            oval((i * .31, .491, .584), (.409, .344, .354), p.lock)
        soft((0, .731, 0), (1.77, .536, 1.565), p.coat)
        soft((0, .537, .799), (1.81, .119, .723), p.trim)
        _stroke(0, .791, .8, .211, .211, pi / 4, WHITE)


def _outfit(style, p):
    soft((0, .793, 0), (1.69, 1.576, .901), p.coat)
    soft((0, .124, 0), (1.684, .174, .931), p.pants if style == "sky" else p.trim)
    cylinder((0, 1.581, 0), (.711, .226, .684), p.skin)
    if style == "sky":
        soft((0, 1.431, -.26), (1.839, .457, .839), p.coat)
        soft((0, .473, .44), (1.143, .418, .116), "#133fae")
        for s in (-1, 1):
            _stroke(s * .218, 1.309, .47, .049, .449, s * .126, WHITE)
        _stroke(-.055, .938, .478, .179, .351, -.521, p.trim)
        _stroke(0, .846, .48, .246, .122, 0, p.trim)
        _stroke(.055, .759, .478, .179, .349, -.521, p.trim)
    else:
        box((0, .845, .45), (.069, 1.398, .041), WHITE)
        for s in (-1, 1):
            _stroke(s * .244, 1.451, .476, .582, .138, s * .394, p.trim)
            _stroke(s * .514, .489, .476, .335, .069, s * .501, p.trim)
        _stroke(.512, 1.074, .481, .212, .212, pi / 4, WHITE)
        if style == "cherry":
            for s in (-1, 1):
                oval((.512 + s * .067, 1.141, .481), (.164, .164, .051), WHITE)


def _clearance(thigh, shin):
    """Project knee and shoe corners onto Y to keep feet grounded between poses."""
    knee = max(.4 * abs(sin(thigh)), .396 * abs(sin(shin)))
    sole = .79 * cos(shin) + .08 * sin(shin)
    sole += .04 * abs(cos(shin)) + .492 * abs(sin(shin))
    return .77 * cos(thigh) + max(knee, sole)


def _leg(p, s, thigh, shin):
    with group(pos=(s * .423, 0, 0), rot=(thigh, 0, 0)):
        soft((0, -.381, 0), (.809, .811, .793), p.pants)
        with group(pos=(0, -.77, 0), rot=(shin - thigh, 0, 0)):
            soft((0, -.245, 0), (.806, .575, .791), p.pants)
            soft((0, -.633, .071), (.824, .32, .954), WHITE)
            soft((0, -.79, .08), (.834, .08, .983), p.coat)
            box((0, -.579, .55), (.452, .074, .032), p.trim)


def _arm(p, s, pose, swing, t, action):
    rx, ry, rz = {
        "walk": (s * swing, 0, .108),
        "run": (s * swing - .296, 0, .213),
        "point": (-1.56, .607, 0) if s > 0 else (0, 0, .12),
        "wave": (-.27, 0, 2.453 + .351 * sin(t * 11)) if s > 0 else (0, 0, .13),
        "hold": (-1.174, -.681, 0),
        "cheer": (-.289, 0, 2.383 + .126 * sin(t * 10)),
        "scared": (-2.206, -.44, -.174),
        "kneel": (-.9, -.156, .128),
    }.get(pose, (0, 0, .084))
    a, b, c = rx * action, s * ry * action, s * (.084 + (rz - .084) * action)
    origin = s * 1.151, 1.313, 0
    with group(pos=origin, rot=(a, b, c)):
        soft((0, -.334, 0), (.594, 1.163, .802), p.coat)
        soft((0, -.814, 0), (.6, .167, .811), p.trim)
        soft((0, -1.138, 0), (.546, .514, .703), p.skin)
    x, y, z = -1.138 * sin(a) * sin(b), -1.138 * cos(a), -1.138 * sin(a) * cos(b)
    return origin[0] + x * cos(c) - y * sin(c), origin[1] + x * sin(c) + y * cos(c), z


def actor(t, style="sky", pose="idle", face="smile", talk=0., look=0., tilt=0., action=1., blink=None):
    """Draw one frame at time t in seconds. Angles in radians. Talk and action range 0–1.

    Returns actor-local XYZ centers. Anatomical left is +X, the waving/pointing hand.
    Use grip for a two-handed prop. Pass blink=True or False to override automatic blinks.
    """
    p = STYLES[style]
    action = min(1., max(0., action))
    if blink is None:
        blink = (t + p.scale * 7) % 3.63 < .122
    moving, run = pose in ("run", "walk"), pose == "run"
    phase = t * (11 if run else 7)
    swing = (.882 if run else .486) * sin(phase) if moving else 0.
    bend = (.815 if run else .303) * cos(phase) if moving else 0.
    legs, hip = {}, 0.
    for s in (-1, 1):
        thigh = -s * swing
        shin = thigh + max(0., s * bend)
        if pose == "kneel":
            thigh, shin = (-1.102, 0) if s > 0 else (0, 2.037)
        legs[s] = thigh * action, shin * action
        hip = max(hip, _clearance(*legs[s]))
    lean = {"kneel": .197, "run": .247, "scared": -.148}.get(pose, 0.) * action
    if pose == "cheer":
        hip += action * .306 * max(0., sin(8 * t))
    breath = .01 * sin(t * 3.7)
    anchors = {}

    def anchor(x, y, z):
        y += breath
        world_y = hip + y * cos(lean) - z * sin(lean)
        world_z = z * cos(lean) + y * sin(lean)
        return x * p.scale, world_y * p.scale, world_z * p.scale

    with group(scale=p.scale), group(pos=(0, hip, 0)):
        for s, angles in legs.items():
            _leg(p, s, *angles)
        with group(rot=(lean, 0, 0)), group(pos=(0, breath, 0)):
            _outfit(style, p)
            for s, name in ((-1, "right"), (1, "left")):
                hand = _arm(p, s, pose, swing, t, action)
                anchors[name] = anchors[name + "_hand"] = anchor(*hand)
            with group(pos=(0, 2.358, .034), rot=(-lean * .66, look, tilt)):
                _head(style, p, face, min(1., max(0., talk)), blink)
            anchors["head"] = anchor(0, 2.358, .034)
    anchors["grip"] = tuple((l + r) / 2 for l, r in zip(anchors["left"], anchors["right"]))
    return anchors
