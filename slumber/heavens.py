"""
Where everything is in the sky, which nobody in the village has any say in.

This is real astronomy, with nothing made up. Give it a date and a time, and it works
out where the Sun, the Moon and the five planets that you can see without a telescope
would be, if you were lying on your back in the middle of England. It also knows about
Jupiter's moons, and eclipses. It knows nothing about the village.

Every star has a fixed address, which works like latitude and longitude: how far round
the sky it is, and how far up or down from the middle. (Astronomers call these right
ascension and declination.) The sky turns overhead once a day, so to point at a star
you need its address and the time. The planets and the Moon wander, so they need a good
deal more arithmetic.

The sums are the well known short ones. For a lifetime either side of now they are never
out by as much as the width of the Moon, and usually by a great deal less.
"""
import functools
import math
from datetime import date

LATITUDE, LONGITUDE = 52.6, -1.6     # a field in Leicestershire, more or less
TILT = 23.4393                       # how far over the Earth is leaning
WOBBLE = 1.397                       # and how far round it goes in a century, like a top that is slowing down
EARTH_KM = 6378.14


# -- angles, all in degrees ------------------------------------------------------
def sin(angle):
    return math.sin(math.radians(angle))


def cos(angle):
    return math.cos(math.radians(angle))


def asin(value):
    return math.degrees(math.asin(max(-1.0, min(1.0, value))))


def acos(value):
    return math.degrees(math.acos(max(-1.0, min(1.0, value))))


def atan2(y, x):
    return math.degrees(math.atan2(y, x)) % 360


def apart(a, b):
    """How far it is from one place in the sky to another."""
    return acos(sin(a[1]) * sin(b[1]) + cos(a[1]) * cos(b[1]) * cos(a[0] - b[0]))


# -- the time, as astronomers count it -------------------------------------------
def days_since_2000(day, minutes, summer=False):
    """Days since noon in Greenwich on New Year's Day in 2000. The clocks in summer are an hour out."""
    return (day - date(2000, 1, 1)).days - .5 + (minutes - 60 * bool(summer)) / 1440


def star_time(days):
    """Which part of the sky is due south. It gains four minutes a day on the clock, which is why the stars change with the seasons."""
    return (280.46061837 + 360.98564736629 * days + LONGITUDE) % 360


def address(along, off):
    """From where it is on the path that the Sun takes, to where it is on a chart of the stars."""
    x, y, z = cos(along) * cos(off), sin(along) * cos(off), sin(off)
    y, z = y * cos(TILT) - z * sin(TILT), y * sin(TILT) + z * cos(TILT)
    return round(atan2(y, x), 3), round(asin(z), 3)


def _since_the_chart(place, days):
    """The addresses are for the year 2000. The whole sky has slid along a little since then, because the Earth wobbles."""
    x, y, z = cos(place[0]) * cos(place[1]), sin(place[0]) * cos(place[1]), sin(place[1])
    y, z = y * cos(TILT) + z * sin(TILT), z * cos(TILT) - y * sin(TILT)
    return address(atan2(y, x) + WOBBLE * days / 36525, asin(z))


def above(place, days):
    """How high up something is, and in which direction: 0 is north, 90 is east. Less than nothing is below the ground."""
    round_, up = _since_the_chart(place, days)
    past = star_time(days) - round_
    height = asin(sin(LATITUDE) * sin(up) + cos(LATITUDE) * cos(up) * cos(past))
    return height, atan2(-cos(up) * sin(past), sin(up) * cos(LATITUDE) - cos(up) * cos(past) * sin(LATITUDE))


# -- the Sun and the Moon --------------------------------------------------------
def along(place, days):
    """The other way: how far round the path of the Sun an address is, from where the Sun crosses the equator in March."""
    x, y, z = cos(place[0]) * cos(place[1]), sin(place[0]) * cos(place[1]), sin(place[1])
    return (atan2(y * cos(TILT) + z * sin(TILT), x) + 3.82e-5 * days) % 360


def _sun_along(days):
    gone = 357.528 + .9856003 * days
    return (280.46 + .9856474 * days + 1.915 * sin(gone) + .02 * sin(2 * gone) - 3.82e-5 * days) % 360


def sun(days):
    return address(_sun_along(days), 0)


# The Moon is pulled about by everything. Each line is one of the wobbles: which angles to add up,
# and how far it pushes the Moon along its path, in millionths of a degree. There are hundreds more.
ALONG = [(0, 0, 1, 0, 6288774), (2, 0, -1, 0, 1274027), (2, 0, 0, 0, 658314), (0, 0, 2, 0, 213618), (0, 1, 0, 0, -185116), (0, 0, 0, 2, -114332), (2, 0, -2, 0, 58793), (2, -1, -1, 0, 57066),
         (2, 0, 1, 0, 53322), (2, -1, 0, 0, 45758), (0, 1, -1, 0, -40923), (1, 0, 0, 0, -34720), (0, 1, 1, 0, -30383), (2, 0, 0, -2, 15327), (0, 0, 1, 2, -12528), (0, 0, 1, -2, 10980),
         (4, 0, -1, 0, 10675), (0, 0, 3, 0, 10034), (4, 0, -2, 0, 8548), (2, 1, -1, 0, -7888), (2, 1, 0, 0, -6766), (1, 0, -1, 0, -5163)]
OFF = [(0, 0, 0, 1, 5128122), (0, 0, 1, 1, 280602), (0, 0, 1, -1, 277693), (2, 0, 0, -1, 173237), (2, 0, -1, 1, 55413), (2, 0, -1, -1, 46271), (2, 0, 0, 1, 32573), (0, 0, 2, 1, 17198),
       (2, 0, 1, -1, 9266), (0, 0, 2, -1, 8822), (2, -1, 0, -1, 8216), (2, 0, -2, -1, 4324), (2, 0, 1, 1, 4200)]
AWAY = [(0, 0, 1, 0, -20905), (2, 0, -1, 0, -3699), (2, 0, 0, 0, -2956), (0, 0, 2, 0, -570), (2, 0, -2, 0, 246), (2, -1, 0, 0, -205), (2, 0, 1, 0, -171), (2, -1, -1, 0, -152)]


def _moon(days):
    """How far along its path the Moon is, how far off it, and how many kilometres away."""
    age = days / 36525
    angles = (297.8502 + 445267.1114 * age, 357.5291 + 35999.0503 * age, 134.9634 + 477198.8675 * age, 93.2721 + 483202.0175 * age)

    def total(table, wave):
        return sum(size * wave(sum(n * angle for n, angle in zip(line, angles))) for *line, size in table)
    along = 218.3165 + 481267.8812 * age + total(ALONG, sin) / 1e6 - WOBBLE * age
    return along % 360, total(OFF, sin) / 1e6, 385001 + total(AWAY, cos)


def moon(days):
    """Its address, and how far away it is, in kilometres."""
    along, off, away = _moon(days)
    return address(along, off) + (round(away),)


def moon_above(days):
    """The Moon is near enough that it matters where on the Earth you are standing: it is lower than it ought to be."""
    place = moon(days)
    height, bearing = above(place, days)
    return height - asin(EARTH_KM / place[2]) * cos(height), bearing


def moon_lit(days):
    """How much of it is lit, from 0 to 1, and whether there is more to come."""
    along, off, _ = _moon(days)
    ahead = (along - _sun_along(days)) % 360
    return (1 - cos(ahead) * cos(off)) / 2, ahead < 180


# ---------------------------------------------------------------------------
# The planets. For each: the size of its path (1 is ours), how far from round it is, how far it
# leans, how far along the planet was in 2000, where it comes nearest to the Sun, and where it
# crosses our path. Then how much each of those changes in a century. They are from NASA.
# ---------------------------------------------------------------------------
PATHS = {
    "Mercury": (.38709927, .20563593, 7.00497902, 252.2503235, 77.45779628, 48.33076593, 3.7e-7, 1.906e-5, -.00594749, 149472.67411175, .16047689, -.12534081),
    "Venus": (.72333566, .00677672, 3.39467605, 181.9790995, 131.60246718, 76.67984255, 3.9e-6, -4.107e-5, -.0007889, 58517.81538729, .00268329, -.27769418),
    "Earth": (1.00000261, .01671123, -.00001531, 100.46457166, 102.93768193, 0, 5.62e-6, -4.392e-5, -.01294668, 35999.37244981, .32327364, 0),
    "Mars": (1.52371034, .0933941, 1.84969142, -4.55343205, -23.94362959, 49.55953891, 1.847e-5, 7.882e-5, -.00813131, 19140.30268499, .44441088, -.29257343),
    "Jupiter": (5.202887, .04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909, -1.1607e-4, -1.3253e-4, -.00183714, 3034.74612775, .21252668, .20469106),
    "Saturn": (9.53667594, .05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448, -1.2506e-3, -5.0991e-4, .00193609, 1222.49362201, -.41897216, -.28867794),
}
PLANETS = ("Mercury", "Venus", "Mars", "Jupiter", "Saturn")


def _from_the_sun(name, days):
    """Where a planet is, as if you were looking down on all of them, and the Sun were in the middle."""
    now = [then + change * days / 36525 for then, change in zip(PATHS[name][:6], PATHS[name][6:])]
    size, squash, lean, along, nearest, crosses = now
    mean = (along - nearest + 180) % 360 - 180
    true = mean + math.degrees(squash) * sin(mean)
    for _ in range(6):                 # Kepler found the rule for this, and that nobody can solve it. You have to creep up on it.
        true += (mean - true + math.degrees(squash) * sin(true)) / (1 - squash * cos(true))
    x, y, turn = size * (cos(true) - squash), size * math.sqrt(1 - squash * squash) * sin(true), nearest - crosses
    return ((cos(turn) * cos(crosses) - sin(turn) * sin(crosses) * cos(lean)) * x - (sin(turn) * cos(crosses) + cos(turn) * sin(crosses) * cos(lean)) * y,
            (cos(turn) * sin(crosses) + sin(turn) * cos(crosses) * cos(lean)) * x - (sin(turn) * sin(crosses) - cos(turn) * cos(crosses) * cos(lean)) * y,
            sin(turn) * sin(lean) * x + cos(turn) * sin(lean) * y)


def ring_tilt(along, off):
    """How far Saturn's rings are tipped towards us. Every fifteen years they are edge on, and vanish."""
    return asin(sin(28.075) * cos(off) * sin(along - 169.508) - cos(28.075) * sin(off))


def saturn_tilt(place):
    """The same, from its address."""
    x, y, z = cos(place[0]) * cos(place[1]), sin(place[0]) * cos(place[1]), sin(place[1])
    return ring_tilt(atan2(y * cos(TILT) + z * sin(TILT), x), asin(z * cos(TILT) - y * sin(TILT)))


def planet(name, days):
    """Its address, how bright it is, how much of it is lit, and how far away it is (1 is as far as the Sun)."""
    here, there = _from_the_sun("Earth", days), _from_the_sun(name, days)
    x, y, z = (b - a for a, b in zip(here, there))
    away, out, ours = math.hypot(x, y, z), math.hypot(*there), math.hypot(*here)
    corner = acos((out * out + away * away - ours * ours) / (2 * out * away))
    along, off = atan2(y, x), asin(z / away)
    tipped = abs(sin(ring_tilt(along, off))) if name == "Saturn" else 0
    bright = {"Mercury": -.42 + .038 * corner - 2.73e-4 * corner ** 2 + 2e-6 * corner ** 3, "Venus": -4.4 + .0009 * corner + 2.39e-4 * corner ** 2 - 6.5e-7 * corner ** 3,
              "Mars": -1.52 + .016 * corner, "Jupiter": -9.4 + .005 * corner, "Saturn": -8.88 + .044 * corner - 2.6 * tipped + 1.25 * tipped ** 2}[name] + 5 * math.log10(out * away)
    return address(along, off) + (round(bright, 1), round((1 + cos(corner)) / 2, 3), round(away, 3))


# ---------------------------------------------------------------------------
# Things for which you want a telescope
# ---------------------------------------------------------------------------
JUPITERS = ("Io", "Europa", "Ganymede", "Callisto")


def jupiter_moons(days):
    """The four that Galileo saw. For each: how far to the west of the middle of Jupiter it is, how far
    to the north (1 is from the middle of Jupiter to the edge), and whether it is on the near side."""
    slow = 172.74 + .00111588 * days
    ours, its = 357.529 + .9856003 * days, 20.02 + .0830853 * days + .329 * sin(slow)
    a, b = 1.915 * sin(ours) + .02 * sin(2 * ours), 5.555 * sin(its) + .168 * sin(2 * its)
    between = 66.115 + .9025179 * days - .329 * sin(slow) + a - b
    near, far = 1.00014 - .01671 * cos(ours) - .00014 * cos(2 * ours), 5.20872 - .25208 * cos(its) - .00611 * cos(2 * its)
    away = math.sqrt(far * far + near * near - 2 * far * near * cos(between))
    corner = asin(near / away * sin(between))
    along = 34.35 + .083091 * days + .329 * sin(slow) + b
    nod = 3.12 * sin(along + 42.8) - 2.22 * sin(corner) * cos(along + 22) - 1.3 * (far - away) / away * sin(along - 100.5)
    then = days - away / 173                    # what you see is where they were three quarters of an hour ago
    io, europa, ganymede, callisto = (start + speed * then + corner - b for start, speed in ((163.8069, 203.4058646), (358.414, 101.2916335), (5.7176, 50.234518), (224.8092, 21.48798)))
    g, h = 331.18 + 50.310482 * then, 87.45 + 21.569231 * then
    places = ((io + .473 * sin(2 * (io - europa)), 5.9057 - .0244 * cos(2 * (io - europa))), (europa + 1.065 * sin(2 * (europa - ganymede)), 9.3966 - .0882 * cos(2 * (europa - ganymede))),
              (ganymede + .165 * sin(g), 14.9883 - .0216 * cos(g)), (callisto + .843 * sin(h), 26.3627 - .1939 * cos(h)))
    return [(round(size * sin(turn), 2), round(-size * cos(turn) * sin(nod), 2), cos(turn) > 0) for turn, size in places]


def _sun_wide(days):
    """From the middle of the Sun to the edge. It is a little bigger in January, when we are nearer."""
    return .26656 / (1.00014 - .01671 * cos(357.529 + .9856003 * days))


def sun_covered(days):
    """How much of the Sun is behind the Moon, from where you are standing: 0 nearly always, and 1 hardly ever."""
    height, bearing = moon_above(days)
    gap = apart((bearing, height), above(sun(days), days)[::-1])
    ours, its = _sun_wide(days), asin(1737.4 / (moon(days)[2] - EARTH_KM * sin(height)))
    if gap >= ours + its:
        return 0.0
    if gap <= abs(ours - its):
        return min(1.0, (its / ours) ** 2)
    a, b = acos((gap ** 2 + ours ** 2 - its ** 2) / (2 * gap * ours)), acos((gap ** 2 + its ** 2 - ours ** 2) / (2 * gap * its))
    lens = ours ** 2 * (math.radians(a) - sin(2 * a) / 2) + its ** 2 * (math.radians(b) - sin(2 * b) / 2)
    return lens / (math.pi * ours ** 2)


def shadow_wide(days):
    """How big the shadow of the Earth is, out where the Moon is."""
    return 1.02 * (asin(EARTH_KM / _moon(days)[2]) + .0024 - _sun_wide(days))


def moon_shaded(days):
    """How far the Moon is into the shadow of the Earth. Less than 0 is not at all, and 1 or more is right inside."""
    along, off, away = _moon(days)
    gap, wide = acos(-cos(off) * cos(along - _sun_along(days))), asin(1737.4 / away)
    return (shadow_wide(days) + wide - gap) / (2 * wide)


# -- night and day ---------------------------------------------------------------
@functools.lru_cache(maxsize=4096)
def _sun_height(tenths):
    return above(sun(tenths / 14400), tenths / 14400)[0]


def sun_height(days):
    """How far up the Sun is. When it is more than about eight degrees down, there are stars."""
    return _sun_height(round(days * 14400))
