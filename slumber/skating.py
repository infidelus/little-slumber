"""
Skating on the pond, when it freezes, which is not often.

You draw a figure on the ice, somebody skates it, and three judges hold up
their marks, out of six, as was once the custom. The program looks at the line you
drew: how long it is, how much it turns, how many sharp corners it has and how
often it crosses itself. That is enough to tell a circle from a star.

The marks use dice of their own, so that nothing else depends on them.
"""
import math
import random

from . import words

DAY = 1440
OPEN, SHUT = 8 * 60, 21 * 60   # the judges keep sensible hours
WIDE, TALL = 372, 236          # the size of the ice you draw on
STEPS = 64                     # how many equal steps a figure is cut into
KEPT = 5                       # lines in the record book
HARD = ("eight", "star", "heart", "spiral")


def _dice(village, *what):
    return random.Random(f"skating {village.seed} {what}")


def frozen(village):
    return bool(village.weather["frozen"])


def is_open(village):
    return frozen(village) and OPEN <= village.minute % DAY < SHUT


# ---- what has been drawn ----------------------------------------------------------------
def _evenly(points, steps=STEPS):
    """The same line, cut into equal steps."""
    lengths = [math.dist(a, b) for a, b in zip(points, points[1:])]
    total = sum(lengths)
    found, i, gone = [], 0, 0.0
    for n in range(steps):
        want = total * n / (steps - 1)
        while i < len(lengths) - 1 and gone + lengths[i] < want:
            gone += lengths[i]
            i += 1
        part = (want - gone) / lengths[i] if lengths[i] else 0
        (ax, ay), (bx, by) = points[i], points[i + 1]
        found.append((ax + (bx - ax) * min(1, part), ay + (by - ay) * min(1, part)))
    return found, total


def _turn(a, b, c):
    """How far you turn at b, on the way from a to c. Left is negative and right is positive."""
    angle = math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])
    return (angle + math.pi) % (2 * math.pi) - math.pi


def _cross(a, b, c, d):
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0


def measure(points):
    """Everything the judges can see: {length, shut, net, corners, crossings, round, wobble}."""
    path, length = _evenly(points)
    size = max(max(p[i] for p in path) - min(p[i] for p in path) for i in (0, 1)) or 1
    gap = math.dist(path[0], path[-1]) / size
    shut = gap < 0.22 and length > size * 1.6
    n = len(path)
    ring = path[:-1] if shut else path
    m = len(ring)
    # Nobody has a perfectly steady hand, so each point is averaged with its neighbours.
    ring = [ring[i] if not shut and i in (0, m - 1) else tuple((ring[i - 1][k] + 2 * ring[i][k] + ring[(i + 1) % m][k]) / 4 for k in (0, 1)) for i in range(m)]

    def bend(i, reach):
        return _turn(ring[(i - reach) % m], ring[i], ring[(i + reach) % m])
    # Each turn is measured over a few steps, so that an unsteady hand is not mistaken for a corner.
    where = range(m) if shut else range(4, m - 4)
    turns = {i: bend(i, 3) for i in where}
    corners = []
    for i in where:
        near = [turns.get((i + k) % m if shut else i + k, 0) for k in range(-3, 4)]
        # A corner turns all at once, and a curve takes its time.
        if abs(turns[i]) > 0.95 and abs(turns[i]) == max(map(abs, near)) and abs(bend(i, 2)) > 0.72 * abs(bend(i, 4)) and not any((i - j) % m < 4 or (j - i) % m < 4 for j, _ in corners):
            corners.append((i, turns[i]))
    small = [bend(i, 1) for i in (range(m) if shut else range(1, m - 1))]
    crossings = sum(_cross(path[i], path[i + 1], path[j], path[j + 1])
                    for i in range(n - 1) for j in range(i + 2, n - 1) if not (shut and i < 3 and j > n - 5))
    area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))) / 2
    bends = [t for t in turns.values() if abs(t) > 0.12]
    wobble = sum(a * b < 0 for a, b in zip(bends, bends[1:]))
    return dict(length=length, shut=shut, gap=gap, straight=math.dist(ring[0], ring[-1]) / max(1, sum(map(math.dist, ring, ring[1:]))), net=sum(small),
                corners=corners, crossings=crossings, round=4 * math.pi * area / length ** 2 if length else 0, wobble=wobble)


def figure(m):
    """What the judges decide it was."""
    net, sharp, cuts = abs(m["net"]), len(m["corners"]), m["crossings"]
    if m["straight"] > 0.94:
        return "line"
    if cuts > 9:
        return "scribble"
    if m["shut"]:
        if 4 <= cuts <= 6 and net > 9:
            return "star"
        # Going once round anything turns you once round. Only an eight brings you back where you began.
        if cuts <= 2 and net < 3:
            return "eight"
        if cuts <= 1:
            # Which way each corner turns, compared with the figure as a whole.
            inward = sum(t * m["net"] < 0 for _, t in m["corners"])
            if inward == 1 and sharp <= 4 and m["round"] > 0.4:
                return "heart"
            if not inward and sharp in (3, 4) and m["round"] < 0.86:
                return "triangle" if sharp == 3 else "square"
            if m["round"] > 0.78 and sharp <= 2:
                return "circle"
            return "potato" if m["round"] > 0.35 else "modern"
        if net > 9 and not sharp:
            return "spiral"
        return "modern"
    if net > 7 and sharp >= 3 and 3 <= cuts <= 6:
        return "star"
    if net > 8.5 and sharp <= 4 and cuts <= 6:
        return "spiral"
    if sharp >= 3 and cuts == 0:
        return "zigzag"
    if cuts == 0:
        return "wave"
    return "loop" if cuts <= 3 else "modern"


# ---- who skates, and who judges -----------------------------------------------------------
def steadiness(village, person):
    """From 0 to 1, and the same for life, apart from what age does to it."""
    age = person.age(village.today())
    return max(0.05, _dice(village, "steady", person.id).random() - max(0, age - 60) * 0.012 + 0.2 * ("daring" in person.traits))


def skaters(village):
    """You, if you live here, and five who have not got out of it in time."""
    people = [p for p in village.living() if p.age(village.today()) >= 7 and not p.guest and not p.you]
    chosen = _dice(village, "skaters", village.minute // DAY).sample(people, min(5, len(people)))
    return [p for p in village.living() if p.you] + chosen


def _how(village, person):
    steady = steadiness(village, person)
    return "very good, and knows it" if steady > 0.85 else "steady" if steady > 0.6 else "keen" if steady > 0.35 else "has borrowed the boots" if steady > 0.15 else "would rather not"


def judges(village, skater):
    """Three, who like three different things."""
    people = [p for p in village.living() if village.is_adult(p) and not p.guest and not p.you and p is not skater]
    _dice(village, "judges", village.minute // DAY).shuffle(people)
    panel, used = [], set()
    for p in people:
        taste = next((t for t in p.traits if t in words.SKATE_TASTES and t not in used), None)
        if taste and len(panel) < 3:
            used.add(taste)
            panel.append((p, taste))
    return panel


def _pleased(taste, m, kind, fell, now):
    """Whether it was the sort of thing that this sort of person likes."""
    return dict(chatty=m["length"] > 900, nosy=m["crossings"] > 0 or kind == "eight", kind=True, grumpy=False, shy=m["length"] < 600, proud=kind in HARD,
                dreamy=kind in ("circle", "spiral", "heart", "wave", "eight"), tidy=m["shut"] and m["gap"] < 0.1, daring=fell or len(m["corners"]) > 2,
                honest=m["wobble"] < 5, early=now < 12 * 60, nightowl=now >= 16 * 60)[taste]


# ---- on to the ice --------------------------------------------------------------------------
def _check(points):
    """What arrives from the browser might be anything."""
    if not isinstance(points, list) or not 8 <= len(points) <= 600:
        raise ValueError("that was hardly a step")
    for p in points:
        if not (isinstance(p, list) and len(p) == 2 and all(type(n) in (int, float) and math.isfinite(n) for n in p)
                and 0 <= p[0] <= WIDE and 0 <= p[1] <= TALL):
            raise ValueError("that went off the edge of the pond")
    if sum(math.dist(a, b) for a, b in zip(points, points[1:])) < 120:
        raise ValueError("that was hardly a step")


def skate(village, points, who):
    if not frozen(village):
        raise ValueError("the pond is not frozen, and you would only get wet")
    if not is_open(village):
        raise ValueError("the judges have gone to bed, and will be back at eight")
    _check(points)
    skater = next((p for p in skaters(village) if p.id == who), None)
    if not skater:
        raise ValueError("they have gone home")
    rink = village.rink = village.rink or dict(day=0, told=0, goes=0, best=[], line=[])
    day, now = village.minute // DAY, village.minute % DAY
    if rink["day"] != day:
        rink.update(day=day, told=0, line=[])
    rink["goes"] += 1
    m = measure(points)
    kind = figure(m)
    dice = _dice(village, "go", rink["goes"])
    risk = (0.05 + 0.09 * min(5, len(m["corners"])) + 0.04 * min(6, m["crossings"])) * (1.25 - steadiness(village, skater))
    fell = None
    if dice.random() < risk:
        fell = round(m["corners"][0][0] / STEPS if m["corners"] else dice.uniform(0.3, 0.8), 2)
        fell = min(0.92, max(0.1, fell))
    neat = 0.5 * max(0, 1 - m["wobble"] / 14) + 0.5 * (max(0, 1 - m["gap"] * 4) if m["shut"] else 0.5)
    marks = []
    for judge, taste in judges(village, skater):
        pleased = _pleased(taste, m, kind, fell is not None, now)
        mark = words.SKATE_FIGURES[kind][1] - 0.4 + 1.1 * neat + (0.7 if pleased else -0.9) + dice.uniform(-0.2, 0.2)
        mark += judge.relations.get(skater.id, 0) / 250 - (0.9 if fell is not None and taste != "daring" else 0)
        marks.append(dict(id=judge.id, name=judge.name, mark=round(min(6, max(0.1, mark)), 1), text=words.SKATE_TASTES[taste][0 if pleased else 1]))
    total = round(sum(j["mark"] for j in marks), 1)
    name = words.SKATE_FIGURES[kind][0]
    record = not rink["best"] or total > rink["best"][0]["total"]
    rink["best"].append(dict(total=total, id=skater.id, name=skater.name, figure=name, on=village.today().isoformat()))
    rink["best"] = sorted(rink["best"], key=lambda b: -b["total"])[:KEPT]
    path, _ = _evenly(points, 48)
    # The marks stay on the ice until the end of the day, and are drawn on the map.
    rink["line"] = [[round(x / WIDE * 2 - 1, 2), round(y / TALL * 2 - 1, 2)] for x, y in path]
    skater.mood = max(-100, min(100, skater.mood + (4 if fell is None else -3)))
    if rink["told"] < 2 and (record or not rink["told"]):
        rink["told"] += 1
        village.tell(f"{skater.name} skated {name} on the pond" + (", and sat down in the middle of it" if fell is not None else "")
                     + f", for {total} out of {6 * len(marks)}." + (" It is a village record." if record and rink["goes"] > 1 else ""), "skating", 5, [skater])
    return dict(figure=name, fell=fell, judges=marks, total=total, most=6 * len(marks), record=record,
                said=dice.choice(words.SKATE_FALLS).format(first=skater.first) if fell is not None else "")


def on_the_map(village):
    """The last line anybody left on the ice today."""
    rink = village.rink
    return rink["line"] if rink and frozen(village) and rink["day"] == village.minute // DAY else []


def page(village):
    return dict(frozen=frozen(village), open=is_open(village), best=village.rink["best"] if village.rink else [],
                skaters=[dict(id=p.id, name="You" if p.you else p.name, how=_how(village, p)) for p in skaters(village)])
