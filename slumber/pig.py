"""
The prize pig, and the two mornings in a year on which she is not where she was left.

First she has to be found. There are footprints on the map, except where she crossed
a road, and three people have seen something. Then she has to be got home across three
fields. If you shoo a pig she runs away from you in a straight line, and she doesn't
stop until there is a tree, a hedge, some mud or a cabbage. If nobody manages it she
comes back by herself at five, because that is when tea is.

The pig uses dice of her own, so that nothing else depends on her.
"""
import heapq
import random
from datetime import date, timedelta

from . import missed
from .mapmaker import HEIGHT, WIDTH

DAY = 1440
GONE, TEA = 7 * 60, 17 * 60
WIDE, TALL = 8, 7                      # the size of a field
WAYS = dict(left=(-1, 0), right=(1, 0), up=(0, -1), down=(0, 1))
FIELDS = [("Long Bottom", 4, 5), ("Nettle Piece", 6, 7), ("Far Too Steep", 8, 11)]      # a name, and how many shoos it should take
NAMES = ["Duchess", "Clementine", "Boadicea", "Gladys", "Mrs Truffle", "Lady Hortensia", "Petunia", "Marjorie"]
COST = {".": 1, ",": 1.5, "g": 1, "a": 0.6, "f": 1, "#": 5, "=": 2}       # she would rather not use the road
SOFT = ".,gaf"                         # what footprints show up on

# where she might be: what it is called, and what somebody noticed
SPOTS = dict(
    allotments=("in among the allotments", "Something has had my lettuces, and it did not stop to shut the gate."),
    bakery=("behind the bakery", "I could smell buns, and then I couldn’t."),
    pond=("by the duck pond", "The ducks are all standing on the path, and they won’t say why."),
    wood=("under the trees", "Something in there is eating last year’s acorns, and it hasn’t been taught to shut its mouth."),
    church=("behind the church", "Somebody has eaten the flowers off Great-Aunt Maud."),
    hall=("behind the village hall", "I heard snoring from behind the hall, and it isn’t a choir night."),
    school=("behind the school", "The children say that there is a new teacher, and that she is much nicer."))
WENT_BY = ["She came past {place} at a fair old trot, and she did not look round.", "I saw her go by {place}. She had somebody’s washing on.",
           "She stopped near {place}, had a think, and went on.", "I said good morning to her by {place}. I thought that it was somebody else."]
STOPPED = dict(
    hedge=["She has stopped at the hedge, and is pretending that she meant to.", "The hedge has stopped her. It did not enjoy it.", "She is at the hedge, and looking at you sideways."],
    tree=["She has met a tree.", "She has stopped at a tree, and is scratching her back on it.", "There was a tree in the way. There is slightly less of it now."],
    mud=["She has found some mud, and is in no hurry.", "Mud! She has forgotten all about you.", "She has stopped in the mud, and is wearing most of it."],
    cabbage=["She has stopped for a cabbage. There is not a cabbage any more.", "That was somebody’s cabbage.", "One cabbage, gone in two bites, and she looked at you for both of them."],
    nowhere=["She would go, but there is something in the way.", "She has nowhere to go in that direction, and has sat down to make the point."])
HOME = [(0, "Nobody has ever seen it done better. The pig looked quite put out."),
        (4, "It was a tidy bit of work. {farmer} said “Not bad”, which has not happened before."),
        (15, "She went the long way round, and so did everybody else."),
        (999, "She saw a good deal of the country, and {farmer} has asked what you were doing with that bucket.")]


def escapes(seed, year):
    """The two mornings in this year on which the gate is not shut properly."""
    dice = random.Random(f"pig {seed} {year}")
    return [date(year, 4, 6) + timedelta(days=dice.randrange(42)), date(year, 9, 8) + timedelta(days=dice.randrange(30))]


def first(seed, year):
    return escapes(seed, year)[0]


def name(village):
    return NAMES[village.seed % len(NAMES)]


def _farmer(village):
    return next((p.first for p in village.living() if p.job == "farmer"), "The farmer")


# -- where she has gone ------------------------------------------------------------
def _hiding_places(village, dice):
    m, found = village.map, {}
    squares = [(x, y) for y in range(1, HEIGHT - 1) for x in range(1, WIDTH - 1)]
    for key in ("bakery", "church", "hall", "school"):
        p = m.places[key]
        found[key] = [(x, p["y"] - 1) for x in range(p["x"] + 1, p["x"] + p["w"] - 1) if m.get(x, p["y"] - 1) == "."]
    found["allotments"] = [s for s in squares if m.get(*s) == "a"]
    found["pond"] = [(x, y) for x, y in squares if m.get(x, y) == "g" and m.get(x, y - 1) == "~"]
    found["wood"] = [(x, y) for x, y in squares if m.get(x, y) == "." and x < 45
                     and sum(m.get(x + a, y + b) == "T" for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0)) >= 5]
    return {key: dice.choice(spots) for key, spots in found.items() if spots}


def _wander(village, start, end, dice):
    """The way she went, which was not the shortest. Every square has been given a price at random."""
    price, best, came, queue = {}, {start: 0}, {}, [(0, start)]
    while queue:
        spent, here = heapq.heappop(queue)
        if here == end:
            break
        if spent > best[here]:
            continue
        for a, b in WAYS.values():
            there = here[0] + a, here[1] + b
            cost = COST.get(village.map.get(*there))
            if cost is None:
                continue
            if there not in price:
                price[there] = cost * (1 + 3 * dice.random())
            if spent + price[there] < best.get(there, 1e9):
                best[there], came[there] = spent + price[there], here
                heapq.heappush(queue, (best[there], there))
    way = [end]
    while way[-1] in came:
        way.append(came[way[-1]])
    return way[::-1] if way[-1] == start else []


def _go(village):
    """Seven in the morning, and somebody has noticed the gate."""
    today = village.today()
    dice = random.Random(f"pig {village.seed} {today.isoformat()}")
    x, y = village.map.places["farm"]["door"]
    spots, trail = _hiding_places(village, dice), []
    order = list(spots)
    dice.shuffle(order)
    for spot in order:
        trail = _wander(village, (x, y), spots[spot], dice)
        if trail:
            break
    if not trail:
        return                                   # there is no way out of the farm, so the pig has had to stay at home
    seen, people = [], [p for p in village.living() if p.age(today) >= 6 and not p.guest and not p.you and p.job != "farmer"]
    witnesses = dice.sample(people, min(3, len(people)))
    landmarks = [p for key, p in village.map.places.items() if key not in ("farm", spot)]
    for part, line in zip((0.4, 0.75), dice.sample(WENT_BY, 2)):
        a, b = trail[int(len(trail) * part)]
        near = min((p for p in landmarks if p["name"] not in seen), key=lambda p: abs(p["door"][0] - a) + abs(p["door"][1] - b))
        seen.append(near["name"])
        seen.append(line.format(place=near["name"]))
    clues = [dict(who=p.id, text=text) for p, text in zip(witnesses, [seen[1], seen[3], SPOTS[spot][1]])] if len(witnesses) == 3 else []
    fields = [make_field(dice, low, high) for _, low, high in FIELDS]
    past = village.pig["past"] if village.pig else []
    village.pig = dict(past=past, now=dict(day=village.minute // DAY, spot=spot, trail=[list(at) for at in trail], clues=clues, looked=[], found=0,
                                           fields=fields, field=0, at=fields[0]["start"], eaten=[], shoos=0, said=""))
    village.tell(f"{name(village)} the pig has got out of {village.place_name('farm')}, and there are footprints. {_farmer(village)} says that the gate was shut. The gate has nothing to add.", "village", 6)


def look(village, spot):
    """You think that you know where she is, or you have clicked on her."""
    now = current(village)
    if not now:
        raise ValueError("the pig is at home")
    if now["found"]:
        raise ValueError("she has been found already")
    if type(spot) is not str or spot not in SPOTS:
        raise ValueError("nobody knows where that is")
    if spot != now["spot"]:
        if spot not in now["looked"]:
            now["looked"].append(spot)
        return dict(found=False, note=f"She isn’t {SPOTS[spot][0]}. There is nothing there but a feeling of having been silly.")
    now["found"] = village.minute
    village.tell(f"{name(village)} the pig has been found {SPOTS[spot][0]}. Finding her was the easy part.", "village", 4)
    return dict(found=True, note=f"There she is, {SPOTS[spot][0]}!")


# -- getting her home ---------------------------------------------------------------
def run(field, at, eaten, way):
    """Where she goes if you send her that way: every square, what stopped her, and whether she has gone out of the gate."""
    a, b = WAYS[way]
    path = []
    while True:
        x, y = at[0] + a, at[1] + b
        if [x, y] == field["gate"]:
            return path + [[x, y]], "gate"
        if not (0 <= x < WIDE and 0 <= y < TALL):
            return path, "hedge" if path else "nowhere"
        thing = field["rows"][y][x]
        if thing == "T":
            return path, "tree" if path else "nowhere"
        at = [x, y]
        path.append(at)
        if thing == "m":
            return path, "mud"
        if thing == "c" and at not in eaten:
            return path, "cabbage"


def shortest(field, at=None, eaten=()):
    """The fewest shoos that will do it, as a list of ways to send her, or None if it can't be done from here."""
    first = (tuple(at or field["start"]), tuple(sorted(map(tuple, eaten))))
    came, queue = {first: None}, [first]
    for here in queue:
        for way in WAYS:
            path, why = run(field, list(here[0]), [list(c) for c in here[1]], way)
            if not path:
                continue
            there = (tuple(path[-1]), tuple(sorted(here[1] + (tuple(path[-1]),))) if why == "cabbage" else here[1])
            if there in came:
                continue
            came[there] = (here, way)
            if why == "gate":
                ways = []
                while came[there]:
                    there, way = came[there]
                    ways.append(way)
                return ways[::-1]
            queue.append(there)
    return None


def make_field(dice, low, high):
    """Trees, mud and cabbages, put down anyhow, until there is a field that takes about as long as it should."""
    best = None
    for _ in range(3000):
        squares = [(x, y) for y in range(TALL) for x in range(WIDE)]
        dice.shuffle(squares)
        rows = [["."] * WIDE for _ in range(TALL)]
        for thing, many in (("T", dice.randint(7, 11)), ("m", dice.randint(1, 2)), ("c", dice.randint(1, 2))):
            for _ in range(many):
                x, y = squares.pop()
                rows[y][x] = thing
        edge = dice.choice([[WIDE, dice.randrange(TALL)], [dice.randrange(WIDE), -1], [dice.randrange(WIDE), TALL]])
        inside = [min(WIDE - 1, edge[0]), min(TALL - 1, max(0, edge[1]))]
        start = [x for x in squares if x[0] < 3][:1]
        if not start or rows[inside[1]][inside[0]] != ".":
            continue
        field = dict(rows=["".join(row) for row in rows], gate=edge, start=list(start[0]))
        ways = shortest(field)
        if not ways:
            continue
        field["best"] = len(ways)
        if low <= len(ways) <= high:
            return field
        if best is None or abs(len(ways) - low) < abs(best["best"] - low):
            best = field
    return best


def shoo(village, way):
    now = current(village)
    if not now or not now["found"]:
        raise ValueError("there is no pig here to shoo")
    if type(way) is not str or way not in WAYS:
        raise ValueError("she can only run left, right, up or down")
    field, dice = now["fields"][now["field"]], random.Random(f"shoo {village.seed} {now['day']} {now['shoos']}")
    path, why = run(field, now["at"], now["eaten"], way)
    if why == "nowhere":
        return dict(path=[], why=why, note=dice.choice(STOPPED[why]), home=False, stuck=shortest(field, now["at"], now["eaten"]) is None)
    now["shoos"] += 1
    if why == "gate":
        now["field"] += 1
        if now["field"] == len(FIELDS):
            return dict(path=path, why=why, note=_home(village), home=True)
        now["at"], now["eaten"] = now["fields"][now["field"]]["start"], []
        return dict(path=path, why=why, note=f"Through the gate, and into {FIELDS[now['field']][0]}!", home=False)
    now["at"] = path[-1]
    if why == "cabbage":
        now["eaten"].append(path[-1])
    return dict(path=path, why=why, note=dice.choice(STOPPED[why]), home=False, stuck=shortest(field, now["at"], now["eaten"]) is None)


def again(village):
    """Take her back to where she came into this field."""
    now = current(village)
    if not now or not now["found"]:
        raise ValueError("there is no pig here to shoo")
    now["at"], now["eaten"] = now["fields"][now["field"]]["start"], []


def ask(village):
    """What the farmer would do."""
    now = current(village)
    if not now or not now["found"]:
        raise ValueError("there is no pig here to shoo")
    ways = shortest(now["fields"][now["field"]], now["at"], now["eaten"])
    farmer = _farmer(village)
    if not ways:
        return dict(note=f"{farmer} shakes their head, and points back to where you came in.")
    left = " Then she is as good as out." if len(ways) == 2 else " And that is her out." if len(ways) == 1 else ""
    return dict(note=f"{farmer} looks at the sky for a bit, and then says “Send her {ways[0]}”.{left}")


def _home(village):
    now, farmer = current(village), _farmer(village)
    best = sum(f["best"] for f in now["fields"])
    said = next(text for over, text in HOME if now["shoos"] - best <= over).format(farmer=farmer)
    _keep(village, said, True)
    village.tell(f"{name(village)} the pig is home again, after {now['shoos']} shoos and three fields. {said}", "village", 6)
    if village.you and (you := village.people.get(village.you["id"])):
        for p in village.living():
            if p.job == "farmer" and p is not you:
                village.recall(p, you, 14, f"{you.first} brought the pig home")
    return said


def _keep(village, said, yours):
    now, today = current(village), village.date_of(village.minute)
    village.pig["past"] = (village.pig["past"] + [dict(day=f"{today.day} {today:%B} {today.year}", spot=SPOTS[now["spot"]][0], yours=yours, shoos=now["shoos"],
                                                       best=sum(f["best"] for f in now["fields"]), at=village.clock(village.minute), said=said)])[-12:]
    village.pig["now"] = None


# -- keeping an eye on her ------------------------------------------------------------
def current(village):
    return village.pig["now"] if village.pig else None


def _outing(year, month):
    """Which of her days out this was: there are two in a year, one in the spring and one in the autumn."""
    return year * 2 + (month > 7)


def watch(village):
    """Called every minute."""
    now, out = village.minute % DAY, current(village)
    if out and (now >= TEA or village.minute // DAY != out["day"]):
        today = village.date_of(village.minute)
        said = missed.line(village, "pig", _outing(today.year, today.month))
        _keep(village, said, False)
        village.tell(f"{name(village)} the pig is home, and nobody had to fetch her. {said}", "village", 5)
    elif now == GONE and not out and village.today() in escapes(village.seed, village.today().year):
        _go(village)


def on_the_map(village):
    now = current(village)
    if not now:
        return dict(name=name(village), out=False)
    way = now["trail"]
    return dict(name=name(village), out=True, found=bool(now["found"]), spot=now["spot"], at=way[-1],
                trail=[[x, y, way[i + 1][0] - x, way[i + 1][1] - y] for i, (x, y) in enumerate(way[:-1]) if village.map.get(x, y) in SOFT])


# -- going to see her, when she's in --------------------------------------------------
# She has got an itch, and it's somewhere else every day. She's seven squares long and three high, with her tail at the left.
ITCHES = {(1, 0): "just above the tail", (2, 0): "on her back, at the tail end", (3, 0): "in the middle of her back", (4, 0): "behind her shoulders", (5, 0): "behind her ear", (1, 1): "on her hip", (2, 1): "on her side, low down",
          (3, 1): "in the very middle", (4, 1): "on her shoulder", (5, 1): "under her chin", (2, 2): "on her knee, of all places", (3, 2): "on her tummy", (4, 2): "just behind her elbow"}
LONG, HIGH, KNOWS = 7, 3, 5
NEAR = [(1.1, "warm", ["Her tail has started going round.", "She’s leaning on the stick.", "She has shut one eye."]), (2.3, "cool", ["She’s being polite about it.", "One ear has moved.", "She says “hm”."]), (99, "cold", ["Nothing at all. She’s looking at your sandwiches.", "She’s wondering what you’re doing.", "She has moved a bit further up."])]
FLOPS = ["That was it! It was {where}. She’s gone down all at once, like a deckchair.", "There! It was {where}. She has sat down with a bump, and is smiling at a wall.", "It was {where}. She said something very long and low, and lay down on your foot.", "It was {where}. You have just seen the happiest pig in the county, and she’s lying on your stick."]
FOOD = {"apple": "An apple", "sprouts": "Sprouts", "gazette": "The Gazette", "crumpet": "A crumpet", "turnip": "A turnip", "custard": "Cold custard", "hat": "Somebody’s hat", "cheese": "Cheese, with a hole in it"}
EATS = ["{it}: she’d walk to {rival} for that. That’s her favourite, and now you know.", "{it}: gone. She looked behind you, to see if there was another one.", "{it}: gone, and no remarks.", "{it}: she ate it, but slowly, and looked at you all the way through.", "{it}: she has put it back over the wall. You can have that one yourself."]
FULL = 3                               # as many things as she'll have in a day


def _sty(village):
    book = dict(dict(day=None, done=False, tries=0, eaten=0, times=0, liked={}), **(village.sty or {}))
    if book["day"] != village.minute // DAY:
        book.update(day=village.minute // DAY, done=False, tries=0, eaten=0)
    return book


def _itch(village):
    return random.Random(f"itch {village.seed} {village.minute // DAY}").choice(list(ITCHES))


def scratch(village, x, y):
    """Try the stick somewhere, and see what she thinks."""
    if current(village):
        raise ValueError("she isn’t in")
    if type(x) is not int or type(y) is not int or not (0 <= x < LONG and 0 <= y < HIGH):
        raise ValueError("that isn’t pig")
    book, itch = _sty(village), _itch(village)
    if book["done"]:
        return dict(heat="there", note=f"{name(village)} hasn’t got an itch any more. She’s only being polite.", done=True)
    book["tries"] += 1
    dice, far = random.Random(f"scratch {village.seed} {book['day']} {book['tries']}"), ((x - itch[0]) ** 2 + (y - itch[1]) ** 2) ** 0.5
    if far:
        village.sty = book
        heat, lines = next((heat, lines) for over, heat, lines in NEAR if far <= over)
        return dict(heat=heat, note=dice.choice(lines), done=False)
    book["done"], book["times"] = True, book["times"] + 1
    village.sty = book
    note = dice.choice(FLOPS).format(where=ITCHES[itch])
    if book["times"] == KNOWS:
        note += f" She knows your boots now. When she hears them, she comes to the gate."
        village.tell(f"{name(village)} the pig has made a friend. She comes to the gate for them, and for nobody else.", "village", 5)
    return dict(heat="there", note=note, done=True)


def _likes(village):
    """What she thinks of everything, from best to worst. No two pigs agree."""
    order = list(FOOD)
    random.Random(f"tastes {village.seed} {name(village)}").shuffle(order)
    return {food: 0 if n == 0 else 4 if n == len(order) - 1 else 1 + (n - 1) // 2 for n, food in enumerate(order)}


def feed(village, food):
    if current(village):
        raise ValueError("she isn’t in")
    if type(food) is not str or food not in FOOD:
        raise ValueError("you haven’t got one of those")
    book = _sty(village)
    if book["eaten"] >= FULL:
        raise ValueError("she’s had three things already, and she’s got a figure to think about. Try her tomorrow")
    likes = _likes(village)[food]
    book["eaten"] += 1
    book["liked"] = dict(book["liked"], **{food: likes})
    village.sty = book
    return dict(note=EATS[likes].format(it=FOOD[food], rival=village.names["rival"] if "rival" in village.names else "Upper Muttering"), likes=likes)


def visiting(village):
    book = _sty(village)
    return dict(done=book["done"], times=book["times"], knows=book["times"] >= KNOWS, full=book["eaten"] >= FULL, food=[dict(key=key, name=text, likes=book["liked"].get(key, -1)) for key, text in FOOD.items()], long=LONG, high=HIGH)


def page(village):
    now, past = current(village), [p if p["yours"] else dict(p, said=missed.line(village, "pig", _outing(int(p["day"][-4:]), 5 if "April" in p["day"] or "May" in p["day"] else 9))) for p in reversed(village.pig["past"])] if village.pig else []
    if not now:
        return dict(on=False, name=name(village), past=past, sty=visiting(village))
    n = now["field"]
    people = [dict(id=c["who"], name=village.people[c["who"]].name, text=c["text"]) for c in now["clues"]]
    return dict(on=True, name=name(village), past=past, found=bool(now["found"]), clues=people, farmer=_farmer(village), shoos=now["shoos"],
                spots=[dict(key=key, name=SPOTS[key][0], looked=key in now["looked"]) for key in SPOTS],
                field=dict(n=n, of=len(FIELDS), name=FIELDS[n][0], wide=WIDE, tall=TALL, rows=now["fields"][n]["rows"], gate=now["fields"][n]["gate"],
                           at=now["at"], eaten=now["eaten"], stuck=shortest(now["fields"][n], now["at"], now["eaten"]) is None) if now["found"] else None)
