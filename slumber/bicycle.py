"""Twice round the village on a borrowed bicycle, against somebody who lives here.

The course goes round by the lanes, and over the grass wherever there isn't one. It's worked out from the map, so it's always
the same in any one village. The riding is all done in web/bicycle.js, and this decides who you're up against, and who won.
"""
import heapq
import math
import random

from . import onfoot

LAPS = 2
GATES = 8
STAR = 3                                             # how many of them you have to beat for a gold star
QUICKEST = 9.0                                       # nobody could go any faster than this, in squares a second
LANE, GRASS = "#,=", ".g"
# How fast they go, how they ride, and what they say when they've won and when they haven't. The easy ones are first.
RIVALS = [
    (3.3, "has a basket on the front with a bear in it", "I wasn’t even trying! I was looking at a duck!", "Again! Again! Again!"),
    (3.8, "has a week’s shopping on the handlebars, and some eggs", "And I haven’t broken one of them.", "I’d have had you, but there was a melon."),
    (4.3, "rides very upright, and raises one hand to everybody", "I’m sorry. That was unworthy. It was marvellous, though.", "The race is not to the swift. That’s Ecclesiastes. It was no help at all."),
    (4.7, "has the right shorts, and wants you to know about them", "It’s mostly in the shorts.", "I think that there’s something wrong with my shorts."),
    (5.05, "doesn’t say how, and nobody likes to ask", "I had a paper round, and all of it was uphill.", "Good for you. I’ll be in the pub. I’ll have been there for a while."),
]
OLDEST, VICAR = 4, 2


def _grid(village):
    rows, blocked = village.map.rows(), set()
    for p in village.map.places.values():
        if not p.get("outdoors"):
            blocked |= {(x, y) for x in range(p["x"], p["x"] + p["w"]) for y in range(p["y"], p["y"] + p["h"])}
    return rows, blocked


def _way(rows, blocked, start, end):
    """The cheapest way from one square to another. Lanes are quicker than grass, and nobody rides close to a wall or a tree."""
    wide, high = len(rows[0]), len(rows)

    def cost(x, y):
        if not (1 <= x < wide - 1 and 1 <= y < high - 1) or (x, y) in blocked or rows[y][x] not in LANE + GRASS:
            return None
        near = any((x + a, y + b) in blocked or rows[y + b][x + a] in "T~B" for a in (-1, 0, 1) for b in (-1, 0, 1))
        return (1 if rows[y][x] in LANE else 1.9) + (.6 if near else 0)

    best, queue, came = {start: 0}, [(0, start)], {}
    while queue:
        so_far, at = heapq.heappop(queue)
        if at == end:
            break
        if so_far > best[at]:
            continue
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            to = (at[0] + a, at[1] + b)
            each = cost(*to)
            if each is None or a and b and (cost(at[0] + a, at[1]) is None or cost(at[0], at[1] + b) is None):
                continue
            far = so_far + each * math.hypot(a, b)
            if far < best.get(to, 1e9):
                best[to], came[to] = far, at
                heapq.heappush(queue, (far, to))
    out = [end]
    while out[-1] != start:
        out.append(came[out[-1]])
    return out[::-1]


def course(village):
    """Once round, as points half a square or so apart, and where the gates are along it. It starts by the pub."""
    if not hasattr(village.map, "lap"):
        rows, blocked = _grid(village)
        places, green = village.map.places, village.map.places["green"]
        free = sorted(at for at in onfoot._reach(village)[0] if at not in blocked and rows[at[1]][at[0]] in LANE + GRASS)
        lanes = [at for at in free if rows[at[1]][at[0]] in "#,"]
        middle, corners = (green["x"] - 3, green["y"] - 1), []
        pub = places["pub"]["door"]
        for n in range(GATES):
            turn = math.atan2(pub[1] - middle[1], pub[0] - middle[0]) + n * math.tau / GATES
            want = (middle[0] + math.cos(turn) * 15, middle[1] + math.sin(turn) * 12.5)
            corners.append(min(lanes, key=lambda at: (math.hypot(at[0] - want[0], at[1] - want[1]), at)))
        corners = [at for n, at in enumerate(corners) if at not in corners[:n]]
        path = []
        for start, end in zip(corners, corners[1:] + corners[:1]):
            path += _way(rows, blocked, start, end)[:-1]
        points = [(x + .5, y + .5) for x, y in path]
        for _ in range(3):                           # round the corners off
            points = [tuple((a + 2 * b + c) / 4 for a, b, c in zip(points[n - 1], points[n], points[(n + 1) % len(points)])) for n in range(len(points))]
        gates = [min(range(len(points)), key=lambda n: math.hypot(points[n][0] - x - .5, points[n][1] - y - .5)) for x, y in corners]
        long = sum(math.dist(points[n - 1], points[n]) for n in range(len(points)))
        village.map.lap = dict(points=[[round(x, 2), round(y, 2)] for x, y in points], gates=gates, long=round(long, 1))
    return village.map.lap


def _riders(village):
    """Who's got a bicycle this year. The youngest one who can, the vicar, whoever's oldest, and two who are in between."""
    folk = sorted((p for p in village.living() if not (p.you or p.guest or p.visiting)), key=lambda p: p.id)
    today, out = village.today(), [None] * len(RIVALS)
    grown = [p for p in folk if village.is_adult(p)]
    out[OLDEST] = max(grown, key=lambda p: p.age(today), default=None)
    out[VICAR] = next((p for p in grown if p.job == "vicar" and p is not out[OLDEST]), None)
    out[0] = min((p for p in folk if 5 <= p.age(today) < 14), key=lambda p: p.age(today), default=None)
    rest = [p for p in grown if p not in out]
    random.Random(f"bicycle {village.seed}").shuffle(rest)
    for n in range(len(out)):
        if out[n] is None and rest:
            out[n] = rest.pop()
    return out


def page(village):
    had, lap = village.bicycle or {}, course(village)
    long = lap["long"] * LAPS
    rivals = [dict(n=n, id=p.id, first=p.first, name=p.name, age=p.age(village.today()), rides=RIVALS[n][1], took=round(long / RIVALS[n][0] * 1000), beaten=n in had.get("beaten", []))
              for n, p in enumerate(_riders(village)) if p]
    return dict(laps=LAPS, star=STAR, rivals=rivals, best=had.get("best"), trail=had.get("trail"), races=had.get("races", 0), **lap)


def finish(village, rival, took, trail):
    """You've been twice round. "rival" is which of them it was against, or -1 for yourself, last time. "took" is in thousandths of a second."""
    now, had = page(village), village.bicycle or dict(races=0, best=None, beaten=[], trail=None)
    them = next((r for r in now["rivals"] if r["n"] == rival), None) if type(rival) is int else None
    if not them and not (type(rival) is int and rival == -1 and had["best"]):
        raise ValueError("there’s nobody there to race")
    if type(took) is not int or not now["long"] * LAPS / QUICKEST * 1000 <= took <= 1_800_000:
        raise ValueError("that isn’t a time that anybody could do")
    if type(trail) is not list or not 2 <= len(trail) <= 1600 or len(trail) % 2 or not all(type(n) is int and 0 <= n <= 2000 for n in trail):
        raise ValueError("nobody could follow the tracks")
    record, won = had["best"] is None or took < had["best"], took < (them["took"] if them else had["best"])
    first = bool(them) and won and rival not in had["beaten"]
    beaten = sorted({*had["beaten"], rival}) if first else had["beaten"]
    village.bicycle = dict(races=had["races"] + 1, best=took if record else had["best"], beaten=beaten, trail=trail if record else had["trail"])
    if first and rival == OLDEST:
        you = village.people[village.you["id"]].name if village.you else "A visitor"
        village.tell(f"{you} has beaten {them['name']}, aged {them['age']}, on a bicycle. {them['first']} has asked for it to be done again, without the wind.", "village", 5, [village.people[them["id"]]])
    says = RIVALS[rival][3 if won else 2] if them else ""
    return dict(won=won, says=says, took=took, best=village.bicycle["best"], record=record, first=first, beaten=len(beaten), star=first and len(beaten) == STAR, races=village.bicycle["races"])


def tally(village):
    beaten = len((village.bicycle or {}).get("beaten", []))
    return beaten, beaten >= STAR
