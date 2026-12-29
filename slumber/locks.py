"""
The locks: three of them, one above the other, on the old canal just past the edge of the map.

Boats want to go up, and boats want to go down, and there's only so much water at the top.
Filling a lock takes one lockful out of the water above it. Emptying one lets it go into the
water below. Everything else follows from that, including the thing that every lock keeper
knows: a boat going down leaves the lock ready for a boat coming up.

There are seven places for a boat to be. The even ones are open water and the odd ones are
locks, so it goes 0 (the bottom), 1 (lock 1), 2, 3 (lock 2), 4, 5 (lock 3), 6 (the top).
"""
import heapq
import random

from . import resident

DAY = 1440
GONE = 9                                    # where a boat is when it has got to where it was going
BOTTOM, TOP = 0, 6
DEEPEST, ROOM = 3, 2                        # lockfuls in one of the two pools in the middle, and boats that will fit in it
MOST_MOVES = 300
WAYS = [w + n for w in "fe" for n in "123"] + [w + n for w in "ud" for n in "0123"]


def begin(flight):
    """Whether each lock is full, how deep the two pools are, and where the boats are."""
    locks, pools, boats = flight
    return tuple(map(int, locks)), tuple(map(int, pools)), tuple(at for at, _ in boats)


def step(state, going, way):
    """What it's like afterwards, and how many lockfuls came from the top. Or it says why not."""
    locks, pools, boats = state
    what, n = way[0], int(way[1])
    if what in "fe":
        k = n - 1
        if locks[k] == (what == "f"):
            raise ValueError(f"lock {n} is {'full' if locks[k] else 'empty'} already")
        pools, cost = list(pools), 0
        if what == "f":
            if n == 3:
                cost = 1
            else:
                left = pools[k] - 1
                if left < 0:
                    raise ValueError(f"there’s no water above lock {n} to fill it with")
                if left == 0 and 2 * n in boats:
                    raise ValueError(f"that would take the last of the water from above lock {n}, and there’s a boat sitting in it")
                pools[k] = left
        elif n > 1:
            pools[k - 1] = min(DEEPEST, pools[k - 1] + 1)                          # any more goes over the weir
        return (locks[:k] + (int(what == "f"),) + locks[k + 1:], tuple(pools), boats), cost
    if n >= len(boats) or boats[n] == GONE:
        raise ValueError("that boat isn’t here")
    at, up = boats[n], what == "u"
    to = at + (1 if up else -1)
    if not BOTTOM <= to <= TOP:
        raise ValueError("there isn’t any more canal that way")
    lock = to if to % 2 else at
    number = lock // 2 + 1
    if bool(locks[lock // 2]) != (lock < max(at, to)):                              # it has to be level with the water that you're going to, or coming from
        raise ValueError(f"the gates won’t open until lock {number} is {'empty' if locks[lock // 2] else 'full'}")
    if to % 2 and to in boats:
        raise ValueError(f"there’s a boat in lock {number} already")
    if to in (2, 4):
        if boats.count(to) >= ROOM:
            raise ValueError("there are two boats there already, and it won’t take a third")
        if pools[to // 2 - 1] < 1:
            raise ValueError("there’s no water there to float in")
    if at in (2, 4) and pools[at // 2 - 1] < 1:
        raise ValueError("it’s sitting on the mud")
    if to == going[n]:
        to = GONE
    return (locks, pools, boats[:n] + (to,) + boats[n + 1:]), 0


def finished(state):
    return all(at == GONE for at in state[2])


def best(state, going):
    """The least water that it can be done with, and then the fewest moves, as (water, [moves])."""
    waiting, came, settled = [(0, 0, state)], {state: ((0, 0), None, None)}, set()
    ways = [w for w in WAYS if w[0] in "fe" or int(w[1]) < len(going)]
    while waiting:
        water, steps, now = heapq.heappop(waiting)
        if now in settled:
            continue
        settled.add(now)
        if finished(now):
            path = []
            while came[now][1] is not None:
                _, now, way = came[now]
                path.append(way)
            return water, path[::-1]
        for way in ways:
            try:
                then, cost = step(now, going, way)
            except ValueError:
                continue
            price = (water + cost, steps + 1)
            if then not in came or price < came[then][0]:
                came[then] = price, now, way
                heapq.heappush(waiting, (*price, then))
    return None


# -- the ten of them -----------------------------------------------------------------------
# What it's called, the locks and pools and boats to begin with, and the least water that will do it.
FLIGHTS = [
    ("One going up", ("000", "22", ((0, 6),)), 1),
    ("One coming down", ("000", "11", ((6, 0),)), 1),
    ("After you", ("000", "32", ((6, 0), (4, 6))), 1),
    ("Hardly any water", ("000", "03", ((6, 0), (0, 6))), 2),
    ("Two down and one up", ("100", "22", ((4, 0), (6, 0), (2, 6))), 1),
    ("A dry spell", ("001", "31", ((4, 0), (6, 0), (0, 6))), 1),
    ("The coal and the milk", ("000", "13", ((6, 0), (0, 6), (0, 6))), 2),
    ("Mud", ("011", "01", ((4, 0), (6, 0), (0, 6))), 2),
    ("August", ("100", "10", ((6, 0), (6, 0), (2, 6))), 3),
    ("Bank holiday Monday", ("100", "11", ((4, 0), (2, 6), (4, 6), (0, 6))), 3),
]
BOATS = ["The Slow Worm", "Dun Hurrying", "Narrow Squeak", "Wet Nellie"]
DONE = ["That’s all of them through, and they’ve all waved.", "The last of them has gone round the bend, and the ducks have come back.", "All through. Somebody’s left a windlass on the grass, and it isn’t yours."]
NEWS = ["{me} was seen at the locks yesterday, leaning on a gate. The boats got through.", "{me} has been working the locks, and only {water} of water went down the hill.", "There were boats through the locks yesterday. {me} did all the winding, and the boats had all the tea."]
ALL = "{me} has worked all ten flights at the locks, and nobody could have done it with less water. There’s been some talk of a hat."
_WORKED_OUT = {}


def _book(village):
    return village.canal or dict(at=None, moves=[], best={}, told=-99)


def tally(village):
    """How many have been done as well as they can be, and whether that's every one."""
    done = _book(village)["best"]
    good = sum(done.get(str(n)) == flight[2] for n, flight in enumerate(FLIGHTS))
    return good, good == len(FLIGHTS)


def _least(state, going):
    """The best way from here. Everything on the way there is remembered too, so that nobody has to wait twice."""
    if (state, going) not in _WORKED_OUT:
        if len(_WORKED_OUT) > 4000:
            _WORKED_OUT.clear()
        found, now = best(state, going), state
        _WORKED_OUT[state, going] = found
        if found:
            water, path = found
            for i, way in enumerate(path):
                now, cost = step(now, going, way)
                water -= cost
                _WORKED_OUT[now, going] = water, path[i + 1:]
    return _WORKED_OUT[state, going]


def _going(number):
    return tuple(to for _, to in FLIGHTS[number][1][2])


def current(village):
    """Which flight it is, how things stand, and how much water has gone."""
    book = _book(village)
    if book["at"] is None:
        return None
    number, state, water = book["at"], begin(FLIGHTS[book["at"]][1]), 0
    for way in book["moves"]:
        state, cost = step(state, _going(number), way)
        water += cost
    return number, state, water


def choose(village, number):
    if type(number) is not int or not 0 <= number < len(FLIGHTS):
        raise ValueError("there isn’t one of those")
    village.canal = dict(_book(village), at=number, moves=[])
    return dict(said="")


def lockfuls(water):
    return f"{['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'][water] if water < 10 else water} lockful{'' if water == 1 else 's'}"


def move(village, way):
    game = current(village)
    if not game or way not in WAYS or type(way) is not str:
        raise ValueError("nobody knows what that does")
    number, state, water = game
    if finished(state):
        raise ValueError("they’ve all gone")
    book = village.canal
    if len(book["moves"]) >= MOST_MOVES:
        raise ValueError("your arms have had enough. You could take some of it back, or start again")
    then, cost = step(state, _going(number), way)
    book = village.canal = dict(book, moves=book["moves"] + [way])
    if not finished(then):
        return dict(done=False)
    water, least = water + cost, FLIGHTS[number][2]
    before, all_before, day = book["best"].get(str(number)), tally(village)[1], village.minute // DAY
    book["best"] = dict(book["best"], **{str(number): water if before is None else min(before, water)})
    everything, dice = tally(village)[1] and not all_before, random.Random(f"locks {village.seed} {number} {day}")
    said = dice.choice(DONE) + (f" It took {lockfuls(water)} from the top, and nobody could do it with less." if water == least else f" It took {lockfuls(water)} from the top, and it can be done with {lockfuls(least).split()[0] if least else 'none'}.")
    if everything:
        said += " That’s all ten of them, and there’s a gold star for it."
    if everything or before is None and day - book["told"] >= 3:
        me = resident.you(village) if village.you else None
        village.tell((ALL if everything else dice.choice(NEWS)).format(me=me.name if me else "A visitor", water=lockfuls(water)), "village", 4, [me] if me else [])
        book["told"] = day
    return dict(done=True, said=said)


def undo(village):
    book = _book(village)
    if not book["moves"]:
        raise ValueError("there’s nothing to take back")
    village.canal = dict(book, moves=book["moves"][:-1])
    return dict(said="")


def ask(village):
    """What to do next, and why."""
    game = current(village)
    if not game or finished(game[1]):
        raise ValueError("there’s nobody waiting")
    number, state, water = game
    going, (locks, pools, boats) = _going(number), state
    found = _least(state, going)
    if found is None:
        return dict(said="“You can’t get them all through from here. Take the last thing back, and ask me again.”", way="")
    more, path = found
    way, n = path[0], int(path[0][1])
    if way[0] in "fe":
        inside, full = [i for i, at in enumerate(boats) if at == 2 * n - 1], way[0] == "f"
        said = f"{'Fill' if full else 'Empty'} lock {n}. "
        if inside:
            said += f"{BOATS[inside[0]]} will {'come up' if full else 'go down'} with it."
        else:
            said += f"There’s nobody in it, but it has to be {'full' if full else 'empty'} before a boat can {'come down into it from above' if full else 'come up into it from below'}."
            if not full and n > 1 and pools[n - 2] == 0:
                said = f"Empty lock {n}. There’s only mud below it, and the water will do some good there."
    else:
        to = boats[n] + (1 if way[0] == "u" else -1)
        said = f"{BOATS[n]} can go {'up' if way[0] == 'u' else 'down'} now. " + (f"Lock {to // 2 + 1} is level, and the gates will open." if to % 2 else "The gates are ready to open, and there’s water to float in." if to != going[n] else "That’s the last of the locks, as far as they’re concerned.")
        if (way[0] == "u") != (going[n] == TOP):
            said = f"{BOATS[n]} had better go back {'up' if way[0] == 'u' else 'down'} for a minute, out of the way."
    if water + more > FLIGHTS[number][2]:
        said += f" You’ll need {lockfuls(water + more)} altogether, from here, and it could have been {lockfuls(FLIGHTS[number][2]).split()[0]}."
    return dict(said=f"“{said}”", way=way)


def page(village):
    book, game, ways = _book(village), current(village), {}
    if game and not finished(game[1]):
        for way in WAYS:
            if way[0] in "fe" or int(way[1]) < len(game[1][2]):
                try:
                    step(game[1], _going(game[0]), way)
                    ways[way] = ""
                except ValueError as problem:
                    ways[way] = str(problem)
    return dict(flights=[dict(name=name, boats=len(start[2]), least=least, best=book["best"].get(str(n))) for n, (name, start, least) in enumerate(FLIGHTS)], star=tally(village)[1],
                game=dict(number=game[0], locks=game[1][0], pools=game[1][1], water=game[2], done=finished(game[1]), moves=len(book["moves"]), ways=ways,
                          boats=[dict(name=BOATS[i], at=at, up=_going(game[0])[i] == TOP) for i, at in enumerate(game[1][2])]) if game else None)
