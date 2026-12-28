"""
The paper round.

Eight papers, eight front doors, and a bicycle that belongs to the shop. Anybody can deliver
eight papers. The question is whether you can do it without going a yard further than you
need to, when three of the people on the round have asked for something. One is up before
anybody else, and another has a dog that remembers you from next door.

Finding the shortest way round is a famous problem, and it gets horrible very quickly as you
add more doors. With eight there are 40,320 ways to do it. Rather than try them all, the shop
works it out by remembering the best way of having been to each handful of houses, which is
what shortest() does, and it takes no time at all.

The doors, the lanes and the people are the real ones, and the round is chosen by the date.
All that's kept is how you did. It uses dice of its own, so that nothing else depends on it.
"""
import random
from collections import deque

from . import resident

DAY = 1440
DOORS, WANTED = 8, 3           # how many papers, and how many people have asked for something
SOON, LATE = 3, 3              # "one of the first three", and "one of the last three"
YARDS = 10                     # how far it is across one square of the map
STAR = 5                       # how many perfect rounds it takes
SHOP = "shop"

# What they've asked for. {a} is whoever asked, and {b} is the other person that it's about.
ASKS = {
    "early": ["{a} is up at five, and wants to be one of the first three.", "{a} reads it before work, so has to be one of the first three.", "{a} would like it while it’s still warm. That means one of the first three."],
    "late": ["{a} isn’t up yet, and the letterbox is a loud one. Leave it until the last three.", "{a} has a baby asleep, or somebody has. Not until the last three.", "{a} doesn’t want to know what’s happened until later. One of the last three, please."],
    "before": ["{a} likes to have read it before {b} has.", "{a} and {b} do the same crossword, and {a} has asked for a start.", "{a} rings up {b} every morning to say what’s in it. So {a} has to have it first."],
    "next": ["{a} has a parcel for {b}. Go straight there afterwards, because it’s a trifle.", "{a} will give you a note for {b}. Take it straight round, and don’t read it.", "{a} has made {b} a boiled egg. Straight there, please, before it goes cold."],
    "apart": ["{a} has a dog that can smell {b}’s cat on you. Don’t do one straight after the other.", "{a} and {b} aren’t speaking, and each of them watches to see where you’ve come from. Not one straight after the other.", "{a} and {b} both like to talk. You’d never get through the two of them, one straight after the other."],
}
PERFECT = ["Nobody could have done it in less.", "There isn’t a shorter way. The shop has checked.", "That’s the shortest round there is, and you’re back before the kettle has boiled."]


# -- the lanes ------------------------------------------------------------------------------
def _from(village_map, door):
    """The way to everywhere from one front door, by road and path, and never across the grass."""
    came, edge = {door: None}, deque([door])
    while edge:
        x, y = here = edge.popleft()
        for there in ((x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y)):
            if there not in came and village_map.get(*there) in ("#", "=", ","):
                came[there] = here
                edge.append(there)
    return came


def _way(came, door):
    squares = [door]
    while came[squares[-1]]:
        squares.append(came[squares[-1]])
    return squares[::-1]


# -- the sums ---------------------------------------------------------------------------------
def suits(asked, order):
    """Whether somebody has got what they asked for. The order is a list of doors."""
    a, b = order.index(asked["a"]), order.index(asked["b"]) if asked["b"] else 0
    return {"early": a < SOON, "late": a >= len(order) - LATE, "before": a < b, "next": b == a + 1, "apart": abs(a - b) > 1}[asked["how"]]


def shortest(far, doors, asks):
    """
    The best order to do them in, and how far that is, in squares. (None, 0) if it can't be done.

    A handful of doors is a number, with one bit for each door that you've been to. For every
    handful, and every door that you might be standing at, only the shortest way there is worth
    remembering. That's 2,048 things to remember, and not 40,320.
    """
    many = len(doors)
    rules = [(one["how"], doors.index(one["a"]), doors.index(one["b"]) if one["b"] else -1) for one in asks]

    def allowed(been, last, door, turn):
        for how, a, b in rules:
            if how == "early" and door == a and turn >= SOON or how == "late" and door == a and turn < many - LATE:
                return False
            if how == "before" and door == b and not been >> a & 1:
                return False
            if how == "next" and (door == b) != (last == a):
                return False
            if how == "apart" and {door, last} == {a, b}:
                return False
        return True

    best = {(0, -1): (0, ())}
    for turn in range(many):
        further = {}
        for (been, last), (sofar, order) in best.items():
            for door in range(many):
                if been >> door & 1 or not allowed(been, last, door, turn):
                    continue
                key, there = (been | 1 << door, door), sofar + far[doors[last] if last >= 0 else SHOP, doors[door]]
                if key not in further or there < further[key][0]:
                    further[key] = there, order + (door,)
        best = further
    if not best:
        return None, 0
    total, order = min((sofar + far[doors[last], SHOP], order) for (_, last), (sofar, order) in best.items())
    return [doors[door] for door in order], total


# -- today's -------------------------------------------------------------------------------------
def _houses(village):
    """Every house with a grown-up in it who isn't you, and which grown-up it is that takes the paper."""
    found = {}
    for p in sorted(village.living(), key=lambda p: (-p.age(village.today()), p.id)):
        if p.home in village.map.places and village.is_adult(p) and not (p.you or p.guest or p.visiting):
            found.setdefault(p.home, p)
    return found


def _set_out(village, day, houses):
    """Choose the doors, and three things to ask for that each make a difference."""
    dice, places = random.Random(f"paperround {village.seed} {day}"), village.map.places
    lanes = _from(village.map, tuple(places[SHOP]["door"]))
    near = sorted(home for home in houses if tuple(places[home]["door"]) in lanes)
    doors = sorted(dice.sample(near, min(DOORS, len(near))))
    ways, far = {}, {}
    for one in [SHOP] + doors:
        came = _from(village.map, tuple(places[one]["door"]))
        for other in [SHOP] + doors:
            ways[one, other] = _way(came, tuple(places[other]["door"]))
            far[one, other] = len(ways[one, other]) - 1
    free, best = shortest(far, doors, [])[1], None
    for _ in range(60 if len(doors) > SOON + LATE else 0):
        asks, about = [], dice.sample(doors, len(doors))
        for how in dice.sample(sorted(ASKS), WANTED):
            asks.append(dict(how=how, a=about.pop(), b=about.pop() if how in ("before", "next", "apart") else "", words=dice.randrange(3)))
        total = shortest(far, doors, asks)[1]
        if total <= free:
            continue
        # The more of them that make a difference, the better. One that you'd have done anyway isn't worth asking for.
        matter = sum(shortest(far, doors, asks[:n] + asks[n + 1:])[1] < total for n in range(WANTED))
        if best is None or matter > best[0]:
            best = matter, asks, total
        if matter == WANTED:
            break
    asks, total = best[1:] if best else ([], free)
    return dict(day=day, doors=doors, asks=asks, best=total, ways=ways, far=far)


def todays(village):
    """It takes a moment to work out, so it's kept with the map until the day changes, or somebody moves."""
    houses, day = _houses(village), village.minute // DAY
    key = day, tuple(sorted(houses))
    if getattr(village.map, "for_papers", (None,))[0] != key:
        village.map.for_papers = key, _set_out(village, day, houses)
    return village.map.for_papers[1], houses


def _book(village):
    return village.paperround or dict(rounds=0, perfect=0, day=-1, best=0)


def _called(door, doors, houses):
    """First names will do, unless there are two of them on the round."""
    who = houses[door]
    return who.name if sum(houses[other].first == who.first for other in doors) > 1 else who.first


def _said(asked, doors, houses):
    return ASKS[asked["how"]][asked["words"]].format(a=_called(asked["a"], doors, houses), b=_called(asked["b"], doors, houses) if asked["b"] else "")


def go(village, order, day):
    """Off you go. The order is a list of doors, and it has to be all of them, once each."""
    game, houses = todays(village)
    if type(order) is not list or not all(type(door) is str for door in order):
        raise ValueError("the shop can’t read that")
    if type(day) is not int or day != game["day"] or not set(order) <= set(game["doors"]):
        raise ValueError("those are yesterday’s papers. There’s a new round to do")
    if sorted(order) != game["doors"]:
        raise ValueError("there’s a paper left in the bag, or else somebody has had two")
    stops = [SHOP] + order + [SHOP]
    total = sum(game["far"][a, b] for a, b in zip(stops, stops[1:]))
    cross = [asked for asked in game["asks"] if not suits(asked, order)]
    if cross:
        names = [_called(asked["a"], order, houses) for asked in cross]
        return dict(won=False, said=f"They’ve all got a paper, but {_list(names)} {'has' if len(names) == 1 else 'have'} rung the shop about it. That one doesn’t count.")
    book, perfect = dict(_book(village)), total == game["best"]
    new = book["day"] != day
    book["rounds"] += new
    was = 0 if new else book["best"]
    book["perfect"] += perfect and was != total
    book.update(day=day, best=min(total, was or total))
    village.paperround = book
    if new:
        for asked in game["asks"]:
            resident.noticed(village, houses[asked["a"]], 2, "{me} brought the paper, and did it just as I’d asked")
    if perfect and was != total and book["perfect"] in (1, STAR):
        me = resident.you(village) if village.you else None
        name = me.name if me else "A visitor"
        village.tell(f"{name} has done the paper round without going a yard out of the way. The shop measured it." if book["perfect"] == 1 else f"{name} has now done {STAR} perfect paper rounds, and the shop has oiled the bicycle.", "village", 4, [me] if me else [])
    if perfect:
        return dict(won=True, perfect=True, said=f"{total * YARDS:,} yards. {random.Random(f'perfect {village.seed} {day}').choice(PERFECT)}")
    return dict(won=True, perfect=False, said=f"Everybody is happy, and it was {total * YARDS:,} yards. There’s a way of doing it that’s {(total - game['best']) * YARDS:,} yards shorter.")


def _list(names):
    names = list(dict.fromkeys(names))
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def tally(village):
    book = _book(village)
    return book["rounds"], book["perfect"] >= STAR


def is_done(village):
    """Whether today's has been done as well as it can be. This doesn't work out what today's is, unless you've been out."""
    book = _book(village)
    return book["day"] == village.minute // DAY and book["best"] == todays(village)[0]["best"]


def page(village):
    game, houses = todays(village)
    book, places = _book(village), village.map.places
    stops = [SHOP] + game["doors"]
    return dict(day=game["day"], doors=[dict(id=door, name=places[door]["name"], who=_called(door, game["doors"], houses), person=houses[door].id) for door in game["doors"]],
                asks=[dict(asked, said=_said(asked, game["doors"], houses)) for asked in game["asks"]], soon=SOON, late=LATE, yards=YARDS, star=STAR,
                ways={f"{a} {b}": game["ways"][a, b] for a in stops for b in stops if a != b},
                best=book["best"] if book["day"] == game["day"] else 0, perfect=book["day"] == game["day"] and book["best"] == game["best"], rounds=book["rounds"], stars=book["perfect"])
