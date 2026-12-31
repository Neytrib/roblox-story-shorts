"""Silent sample. Replace this module for each new original film."""
from math import sin, cos, pi
from stage import Camera, group, soft, oval, cylinder
from cast import actor
import village

DURATION = 5.6
DEMO_WORDS = [
    [.05, .30, "My"], [.32, .66, "alarm"], [.69, 1.04, "clock"],
    [1.13, 1.50, "grew"], [1.52, 2.07, "legs."],
    [2.36, 2.66, "Now"], [2.69, 2.90, "I"], [2.94, 3.31, "have"],
    [3.31, 3.44, "to"], [3.46, 3.87, "catch"], [3.89, 4.19, "it"],
    [4.24, 4.44, "to"], [4.46, 4.78, "hit"], [4.83, 5.46, "snooze!"],
]


def smooth(t):
    t = min(1, max(0, t))
    return t*t*(3-2*t)


def alarm(t, legs):
    """The clock runs on alternating feet and keeps the stance foot on the floor."""
    navy, gold, red = '#34274a', '#ffbd13', '#f12545'
    phase = max(0, t-1.87)*15
    stride = .87*sin(phase)
    lift = .77*legs + .17*abs(sin(phase))
    with group((0, .885+lift, 0), (0, 0, .08*sin(phase)+.047*sin(t*23))):
        for side in (-1, 1):
            if legs > .002:
                with group((side*.483, -.633, 0), (side*stride, 0, 0)):
                    soft((0, -.415*legs, 0), (.26, .91*legs, .28), navy)
                    soft((0, -.847*legs, .061), (.491, .277*legs, .653), '#fffaf0')
                    soft((0, -.971*legs, .061), (.496, .108*legs, .659), red)
            with group((side*.641, .82, 0), (0, 0, -side*.5+.14*sin(42*t))):
                cylinder((0, .02, 0), (.1, .618, .1), navy)
                oval((0, .221, 0), (.803, .417, .689), gold)
                cylinder((0, .121, 0), (.816, .092, .711), '#f18515')
        with group(rot=(pi/2, 0, 0)):
            cylinder((0, 0, 0), (1.911, .727, 1.911), red)
            cylinder((0, .394, 0), (1.684, .097, 1.684), navy)
            cylinder((0, .453, 0), (1.517, .049, 1.517), '#fff7db')
        for i in range(12):
            with group(rot=(0, 0, -pi*i/6)):
                soft((0, .648, .493), (.058, .128, .038), red if i%3==0 else navy)
        for a, length in ((.928, .383), (-t*1.835, .536)):
            with group(rot=(0, 0, a)):
                soft((0, length/2, .527), (.096, length, .063), navy)
        oval((0, 0, .556), (.214, .214, .087), red)
        soft((0, 1.039, 0), (.452, .162, .251), red)


def shot(t):
    if t < 2.29:
        growth = smooth((t-1.08)/.49)
        with group((0, 0, .3), (0, .27-.43*t/2.29, 0)):
            alarm(t, growth)
        zoom = smooth((t-.58)/1.07)
        return Camera((.28, 1.213+.35*zoom, 4.535+1.489*zoom),
                      (0, .997+.739*growth, .3), 55, .051*sin(t*3), village.room)
    if t < 3.35:
        u = t-2.29
        actor(t, pose='scared', face='shock', tilt=-.181, action=smooth(u/.25))
        return Camera((.444-u*.581, 3.941, 6.727-2.52*smooth(u)),
                      (0, 3.781, 0), 51, -.057*sin(u*3.14), village.room)
    u = t-3.35
    # Track back at the speed of the escaping clock.
    z = -1+u*3.2
    with group((-.75+.25*sin(4*u), 0, z-2.31), (0, .19, 0)):
        actor(t, pose='run', face='angry', tilt=-.23)
    with group((.44+.325*cos(4*u), 0, z), (0, .17*cos(5*u), 0)):
        alarm(t, 1)
    return Camera((-.75+.51*u, 2.335, z+7.543-.31*u), (0, 2.382, z-1.593),
                  59, .037*sin(5*u), village.street)
