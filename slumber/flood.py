"""
The day the river comes up, which is once a year, on a weekday in November.

It has been raining in the hills. The water will be over the bank at three in the
afternoon, and there are three lanes with cottages on them, and only so many sandbags.
Water goes everywhere that it can, one square at a time. Hedges don't stop it and walls
do. You may try the sandbags out with a bucket as often as you like beforehand.

There are always just enough bags, and never one to spare. The smallest number that will
do is worked out properly, by finding how much water could get through at once.

It uses dice of its own, so that nothing else depends on it.
"""
import random
from collections import deque
from datetime import date, timedelta

from . import words

DAY = 1440
WARNED, OVER, GONE = 8 * 60, 15 * 60, 12 * 60          # when the news comes, when the water does, and (the next day) when it has gone
WIDE, TALL = 9, 8
BAGS = (3, 4, 5)               # in each of the three lanes
HOMES = 3
LANES = ["Pudding Lane", "Duck End", "Low Row", "Wet Lane", "Pound Lane", "Nettle Bottom", "Frog Street", "The Shallows"]
SIDES = [(1, 0), (0, 1), (-1, 0), (0, -1)]
DRY = ["{a} has asked for the sandbags to be left where they are, for the look of it.", "{a} watched the water stop at the bags, and told it what they thought of it.", "{a} had put the piano upstairs, and now has a piano upstairs."]
SOAKED = ["{a} has found a trout in the hall, and is not going to discuss it.", "{a} says the kitchen floor has never been so clean.", "{a} came downstairs by boat."]


def day_for(seed, year):
    dice = random.Random(f"flood {seed} {year}")
    day = date(year, 11, 8) + timedelta(days=dice.randrange(21))
    while day.weekday() > 4:
        day += timedelta(days=1)
    return day


# -- the lanes ---------------------------------------------------------------------------
def _near(x, y):
    return [(x + dx, y + dy) for dx, dy in SIDES if 0 <= x + dx < WIDE and 0 <= y + dy < TALL]


def spread(rows, bags):
    """Where the water gets to, and when: {square: how many squares it has come}. It goes into a cottage, but not out again."""
    found = {(x, y): 0 for y in range(TALL) for x in range(WIDE) if rows[y][x] == "~"}
    queue = deque(sorted(found))
    while queue:
        here = queue.popleft()
        if rows[here[1]][here[0]] == "H":
            continue
        for there in _near(*here):
            if there not in found and there not in bags and rows[there[1]][there[0]] != "#":
                found[there] = found[here] + 1
                queue.append(there)
    return found


def fewest(rows, most=9):
    """
    The fewest bags that keep every cottage dry, and one way of laying them. None if it would take more than `most`.

    Every square of grass will let one stream of water through. If no more than four separate
    streams can reach the doors, then four bags are enough, and it is known where they go.
    """
    def ways(node):
        (x, y), out = node
        if not out:                                   # through the square itself: grass once, a hedge as often as you like
            return [(((x, y), True), 99 if rows[y][x] in "~h" else 1)] if rows[y][x] != "H" else []
        return [((n, False), 99) for n in _near(x, y) if rows[n[1]][n[0]] not in "#~"]

    used = {}
    room = lambda a, b, most_here: most_here - used.get((a, b), 0)
    back = {}
    river = [((x, y), False) for y in range(TALL) for x in range(WIDE) if rows[y][x] == "~"]
    streams = 0
    while True:
        came, queue, end = {r: None for r in river}, deque(river), None
        while queue and not end:
            here = queue.popleft()
            if rows[here[0][1]][here[0][0]] == "H":
                end = here
                break
            for there, wide in ways(here):
                if there not in came and room(here, there, wide) > 0:
                    came[there] = here
                    queue.append(there)
            for there in back.get(here, []):          # a stream can be sent back, if another can go round it
                if there not in came and used.get((there, here), 0) > 0:
                    came[there] = here
                    queue.append(there)
        if not end:
            return streams, sorted([x, y] for (x, y), out in came if not out and rows[y][x] == "." and ((x, y), True) not in came)
        streams += 1
        if streams > most:
            return None
        while came[end]:
            a, b = came[end], end
            if used.get((b, a), 0) > 0:
                used[b, a] -= 1
            else:
                used[a, b] = used.get((a, b), 0) + 1
                if a not in back.setdefault(b, []):
                    back[b].append(a)
            end = a


def lane(dice, bags):
    """A lane by the river, for which that many bags are just enough, and where the easy answers are not."""
    while True:
        grid = [["."] * WIDE for _ in range(TALL)]
        across = dice.random() < 0.5
        edge = [(x, TALL - 1) for x in range(WIDE)] if across else [(0, y) for y in range(TALL)]
        for x, y in edge:
            grid[y][x] = "~"
        for _ in range(dice.randint(6, 8)):           # garden walls, and a few hedges
            x, y, (dx, dy), what = dice.randrange(WIDE), dice.randrange(TALL), dice.choice(SIDES), dice.choice("####h")
            for _ in range(dice.randint(2, 4)):
                if 0 <= x < WIDE and 0 <= y < TALL and grid[y][x] == ".":
                    grid[y][x] = what
                x, y = x + dx, y + dy
        homes = []
        for _ in range(60):
            x, y = dice.randrange(WIDE), dice.randrange(TALL)
            if len(homes) < HOMES and grid[y][x] == "." and (TALL - 1 - y if across else x) >= 3 and all(abs(x - a) + abs(y - b) >= 3 for a, b in homes):
                homes.append((x, y))
        if len(homes) < HOMES:
            continue
        for x, y in homes:
            grid[y][x] = "H"
        rows = ["".join(row) for row in grid]
        water = spread(rows, set())
        steps = {n for h in homes for n in _near(*h) if rows[n[1]][n[0]] in ".h" and n in water}
        bank = {n for e in edge for n in _near(*e) if rows[n[1]][n[0]] in ".h"}
        if not all(h in water for h in homes) or len(steps) < bags + 2 or len(bank) < bags + 2:
            continue
        found = fewest(rows, bags)
        if found and found[0] == bags:
            return rows, found[1]


# -- the day itself --------------------------------------------------------------------------
def current(village):
    return village.flood["now"] if village.flood else None


def is_open(village):
    now = current(village)
    return bool(now) and not now["over"]


def _begin(village):
    dice = random.Random(f"lanes {village.seed} {village.today().isoformat()}")
    river = village.map.places["bridge"]["x"]
    lived_in = {p.home for p in village.living() if not (p.guest or p.visiting or p.you)}
    homes = sorted((k for k, p in village.map.places.items() if p["kind"] == "home" and k in lived_in), key=lambda k: (abs(village.map.places[k]["door"][0] - river), k))
    names, lanes = dice.sample(LANES, len(BAGS)), []
    for n, bags in enumerate(BAGS):
        rows, answer = lane(dice, bags)
        lanes.append(dict(name=names[n], rows=rows, bags=bags, answer=answer, laid=[], held=False, tries=0, helped=0, homes=homes[n * HOMES:(n + 1) * HOMES]))
    past = village.flood["past"] if village.flood else []
    village.flood = dict(past=past, now=dict(day=village.minute // DAY, lanes=lanes, over=False))
    village.tell(f"It has been raining in the hills all week. The {village.names['river']} will be over the bank by three, and everybody is being very calm about it, loudly.", "village", 6)


def watch(village):
    """Called every ten minutes."""
    now, clock = current(village), village.minute % DAY
    if now:
        if not now["over"] and (clock >= OVER or village.minute // DAY != now["day"]):
            _comes_up(village, now)
        elif now["over"] and village.minute >= (now["day"] + 1) * DAY + GONE:
            village.flood["now"] = None
    elif clock == WARNED and village.today() == day_for(village.seed, village.today().year):
        _begin(village)


def _comes_up(village, now):
    now["over"] = True
    dice, today = random.Random(f"wet {village.seed} {now['day']}"), village.today()
    dry, wet, tales = 0, 0, []
    you = village.people.get(village.you["id"]) if village.you else None
    for one in now["lanes"]:
        for key in one["homes"]:
            here = [p for p in village.living() if p.home == key and not p.you]
            grown = [p for p in here if village.is_adult(p)]
            for p in here:
                p.mood += 6 if one["held"] else -6
                if you and one["held"]:
                    village.recall(p, you, 5, "they kept the river out of our kitchen")
            if grown:
                tales.append((one["held"], dice.choice(grown)))
        if one["held"]:
            dry += HOMES
        else:
            wet += HOMES
    held = [one["name"] for one in now["lanes"] if one["held"]]
    if not wet:
        text = f"The {village.names['river']} came over the bank at three o’clock, looked at the sandbags, and went round. Not one cottage got wet."
    elif not dry:
        text = f"The {village.names['river']} came over the bank at three o’clock, and in at a good many front doors. Everybody is upstairs, and there is soup."
    else:
        text = f"The {village.names['river']} came over the bank at three o’clock. {' and '.join(held)} stayed dry, and the rest of us have wet socks."
    dice.shuffle(tales)
    said = [dice.choice(DRY if was else SOAKED).format(a=p.name) for was, p in tales[:1]]
    village.tell(" ".join([text] + said), "village", 7, [p for _, p in tales[:1]])
    village.flood["past"] = (village.flood["past"] + [dict(date=f"{today.day} {today:%B %Y}", dry=dry, wet=wet, text=" ".join([text] + said))])[-12:]


# -- the sandbags ------------------------------------------------------------------------------
def _lane(village, n):
    now = current(village)
    if not now or now["over"]:
        raise ValueError("it is too late for sandbags")
    if type(n) is not int or not 0 <= n < len(now["lanes"]):
        raise ValueError("there is no such lane")
    return now["lanes"][n]


def lay(village, n, bags):
    """Put the bags down and pour a bucket out. Says where the water went, and whether everybody stayed dry."""
    one = _lane(village, n)
    if type(bags) is not list or len(bags) > one["bags"] or any(type(b) is not list or len(b) != 2 or any(type(v) is not int for v in b) for b in bags):
        raise ValueError(f"there are only {words.NUMBERS[one['bags']]} sandbags for this lane")
    if len({tuple(b) for b in bags}) != len(bags) or any(not (0 <= x < WIDE and 0 <= y < TALL) or one["rows"][y][x] != "." for x, y in bags):
        raise ValueError("a sandbag has to go on the grass")
    if one["held"]:
        raise ValueError("those are holding. Leave them alone")
    water = spread(one["rows"], {tuple(b) for b in bags})
    wet = [[x, y] for x, y in water if one["rows"][y][x] == "H"]
    one["tries"] += 1
    one["laid"] = [list(b) for b in bags]
    one["held"] = not wet
    return dict(water=[[x, y, far] for (x, y), far in water.items()], wet=len(wet), held=one["held"])


def ask(village, n, bags):
    """Somebody who has seen it all before points at a place where a bag should go."""
    one = _lane(village, n)
    if one["held"]:
        raise ValueError("those are holding. Leave them alone")
    bags = bags if type(bags) is list else []
    where = next((b for b in one["answer"] if b not in bags), None)
    if not where:
        raise ValueError("you have thought of everything already. Pour the bucket")
    one["helped"] += 1
    return where


def level(village):
    """How far over the bank it is, from 0 to 1."""
    now = current(village)
    if not now:
        return 0
    clock = village.minute - now["day"] * DAY
    if clock < OVER:
        return round(max(0, clock - WARNED) / (OVER - WARNED) * 0.45, 2)
    if clock < OVER + 60:
        return round(0.45 + (clock - OVER) / 60 * 0.55, 2)
    return round(max(0, min(1, (DAY + GONE - clock) / 720)), 2)


def on_the_map(village):
    now = current(village)
    return dict(on=bool(now), open=is_open(village), level=level(village), bags=[k for one in now["lanes"] if one["held"] for k in one["homes"]] if now else [])


def _helper(village):
    able = [p for p in village.living() if village.is_adult(p) and not (p.guest or p.visiting or p.you)]
    return min(able, key=lambda p: (p.born, p.id)).first if able else "Nobody"


def page(village):
    now, past = current(village), list(reversed(village.flood["past"])) if village.flood else []
    if not now:
        return dict(on=False, river=village.names["river"], past=past)
    people = {}
    for p in village.living():
        if village.is_adult(p) and not p.you:
            people.setdefault(p.home, p)
    return dict(on=True, open=is_open(village), river=village.names["river"], day=now["day"], helper=_helper(village), past=past,
                lanes=[dict(name=one["name"], rows=one["rows"], bags=one["bags"], laid=one["laid"], held=one["held"], tries=one["tries"],
                            water=[[x, y, far] for (x, y), far in spread(one["rows"], {tuple(b) for b in one["laid"]}).items()] if one["held"] or now["over"] else [],
                            homes=[dict(id=people[k].id, name=people[k].name) for k in one["homes"] if k in people]) for one in now["lanes"]])
