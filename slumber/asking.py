"""
Asking the way.

Three times a day, somebody gets lost and pulls in at the side of the road. You tell them
the way, and they do exactly what you said, which is not always what you meant.

What you give them is a short list: "the second on the left, and then the first on the
right". It is really a very small computer program. Every turning counts, and that includes
the paths up to people's front doors. When the list runs out they keep straight on, and they
will stop if they pass the place that they want. Some of them have a peculiarity, which they
do mention, and then you have to allow for it.

There is always a way to do it with as many turnings as the driver can remember. The lanes
come from the map, and each day's three drivers from the date, so nothing is kept except for
what you told them. It uses dice of its own, so that nothing else depends on it.
"""
import random
from collections import deque

DAY = 1440
OPENS, SHUTS = 9 * 60, 17 * 60
DRIVERS = 3
GOES = 3                       # how often they will come back and ask again
FURTHEST = 8                   # nobody can count more turnings than this
NTH = ["", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth"]
KINDS = ("home", "pub", "shop", "bakery", "school", "hall", "surgery", "church")
BACK_LANE, TOP, BOTTOM = 37, 5, 41      # where mapmaker.py puts them

# What is in the van, what colour that is, and what they say when they wind down the window.
LOADS = [
    ("a piano", "plum", "It’s been in the back since Tuesday, and it’s started playing by itself on the bumps."), ("a grandfather clock", "green", "It says that I’m four hours late, and it’s right."), ("nine hundred daffodil bulbs", "mustard", "They were only bulbs when I set off."),
    ("a bath", "blue", "It’s full of my sandwiches."), ("a stuffed bear", "red", "He’s in the front. He likes to see out."), ("a harp", "grey", "I’d thought that it was a very big toast rack."),
    ("a tuba", "blue", "I’ve been using it as a horn. People do get out of the way."), ("a rocking horse", "red", "It’s the only one of us that has enjoyed this."), ("a very large cheese", "mustard", "I’ve had the window open since the motorway."),
    ("forty folding chairs", "green", "They unfold."), ("a suit of armour", "grey", "It’s got its own seat belt."), ("some bees", "mustard", "I’d rather not stop for long."), ("a wardrobe", "plum", "Somebody is in it. We don’t talk about it."),
    ("a barrel organ", "red", "The monkey is following in a car."), ("a garden gnome, life size", "blue", "They’re all life size, if you think about it."), ("a mangle", "grey", "The satellite navigation says that we’re in the sea."),
]
# The peculiarities. The key is what the program has done to it before it is run.
QUIRKS = {
    "none": ["Just tell me, and I’ll do it.", "I’ll do exactly what you say. That’s how I got here.", "I’m very good at being told."],
    "mirror": ["I ought to say that I’ve never got the hang of left and right. I always do the other one."],
    "late": ["I never see the first turning until I’ve gone past it. I start counting from the one after."],
    "backwards": ["I always remember things back to front. The last thing you say is the first thing I’ll do."],
}


# ---------------------------------------------------------------------------
# The lanes. There are four roads: the high street, two lanes across it, and the
# back lane that joins those two at the bottom. A place on one of them is a
# number, which goes up to the east along the high street and the back lane, and
# to the south down the other two. A heading is 1 if the number is going up.
# ---------------------------------------------------------------------------
class Lanes:
    def __init__(self, village_map):
        self.map = village_map
        west, east = village_map.lanes
        bank = min(x for (x, y) in enumerate(village_map.road_y) if village_map.get(x, y) == "=") + 4      # just over the bridge
        self.ends = {"high": (0, bank), "west": (TOP, BOTTOM), "east": (TOP, BOTTOM), "back": (west, east)}
        self.turnings = {road: {} for road in self.ends}        # (how far along, which side of it) -> where it goes
        self.beside = {road: {} for road in self.ends}          # how far along -> the places whose front doors are on the road
        self.places = {}                                        # the ones that anybody could be sent to
        for lane, x in (("west", west), ("east", east)):
            cross = village_map.road_y[x]
            for side in (-1, 1):
                self.turnings["high"][x, side] = dict(road=lane, at=cross, way=side)
                self.turnings[lane][cross, side] = dict(road="high", at=x, way=side)
                self.turnings["back"][x, side] = dict(road=lane, at=BACK_LANE, way=side)
        self.turnings["west"][BACK_LANE, 1] = dict(road="back", at=west, way=1)
        self.turnings["east"][BACK_LANE, -1] = dict(road="back", at=east, way=-1)
        for key, place in village_map.places.items():
            if place["kind"] in KINDS:
                self._join_up(key, place)

    def _join_up(self, key, place):
        """Find where the path from a front door comes out on to a road."""
        door = tuple(place["door"])
        edge, came = deque([door]), {door: None}
        while edge:
            here = edge.popleft()
            if self.map.get(*here) == "#":
                break
            for there in ((here[0], here[1] + 1), (here[0], here[1] - 1), (here[0] + 1, here[1]), (here[0] - 1, here[1])):
                if there not in came and (self.map.get(*there) in (",", "#")):
                    came[there] = here
                    edge.append(there)
        else:
            return
        road, at = self._which_road(here)
        if not self.ends[road][0] < at < self.ends[road][1]:
            return
        if here == door:
            self.beside[road].setdefault(at, []).append(key)
        else:
            last = came[here]
            side = last[0] - here[0] if road in ("west", "east") else last[1] - here[1]
            if not side:                                 # it comes out where the road goes round a corner
                side = 1 if (door[0] > here[0] if road in ("west", "east") else door[1] > here[1]) else -1
            path = []
            while last:
                path.append(list(last))
                last = came[last]
            there = self.turnings[road].get((at, side))
            if there and "road" in there:
                return                                   # it comes out in the middle of a crossroads, and would only confuse people
            if there:
                there["places"].append(key)
            else:
                self.turnings[road][at, side] = dict(places=[key], path=path, joins=list(here))
        self.places[key] = (road, at)

    def _which_road(self, square):
        x, y = square
        west, east = self.map.lanes
        if x in (west, east):
            return ("west" if x == west else "east"), y
        return ("back", x) if y == BACK_LANE and west < x < east else ("high", x)

    def squares(self, road, at, way):
        """The squares that are driven over in getting to somewhere from the one before it."""
        if road in ("west", "east"):
            return [[self.map.lanes[road == "east"], at]]
        if road == "back":
            return [[at, BACK_LANE]]
        ys = self.map.road_y
        return [[at, ys[at]]] if ys[at] == ys[at - way] else [[at, ys[at - 1]], [at, ys[at]]] if way > 0 else [[at + 1, ys[at]], [at, ys[at]]]


def lanes(village):
    if not hasattr(village.map, "for_driving"):
        village.map.for_driving = Lanes(village.map)
    return village.map.for_driving


def _side(road, way, turn):
    """Which side of the road is on somebody's left (or right) depends on which way they are going."""
    left = -way if road in ("high", "back") else way
    return left if turn == "left" else -left


def _leg(net, state, wanted, target, hole):
    """Drive along one road, as far as the turning that is wanted, or until something happens. Returns (what, where, squares)."""
    road, at, way = state
    squares, passed, end = [], 0, net.ends[road][way > 0]
    while at != end:
        at += way
        if hole == (road, at):
            return "hole", "", squares
        squares += net.squares(road, at, way)
        if target in net.beside[road].get(at, ()):
            return "there", target, squares
        if wanted:
            turning = net.turnings[road].get((at, _side(road, way, wanted[1])))
            passed += bool(turning)
            if turning and passed == wanted[0]:
                if "road" in turning:
                    return "turned", (turning["road"], turning["at"], turning["way"]), squares
                here = turning["places"]
                return "there" if target in here else "wrong", target if target in here else here[0], squares + ([] if squares[-1] == turning["joins"] else [turning["joins"]]) + turning["path"]
    return "end", road + ("+" if way > 0 else "-"), squares


def _as_heard(program, quirk):
    """What the driver does about it, which is not quite what was said."""
    if quirk == "mirror":
        return [(n, "right" if turn == "left" else "left") for n, turn in program]
    if quirk == "late":
        return [(n + 1, turn) for n, turn in program]
    return program[::-1] if quirk == "backwards" else list(program)


def drive(net, start, program, quirk, target, hole=None):
    """Do as you were told. Returns what happened, where, and every square that was driven over."""
    state, squares = start, []
    for wanted in _as_heard(program, quirk) + [None]:
        what, where, more = _leg(net, state, wanted, target, hole)
        squares += more
        if what != "turned":
            return dict(what=what, where=where, path=squares)
        state = where


def shortest(net, start, quirk, target, hole=None):
    """The fewest turnings that will do it, or None if it can't be done."""
    counts = range(2, FURTHEST + 2) if quirk == "late" else range(1, FURTHEST + 1)
    edge, seen = deque([(start, [])]), {start}
    while edge:
        state, so_far = edge.popleft()
        if _leg(net, state, None, target, hole)[0] == "there":
            return _as_said(so_far, quirk)
        for turn in ("left", "right"):
            for n in counts:
                what, where, _ = _leg(net, state, (n, turn), target, hole)
                if what == "there":
                    return _as_said(so_far + [(n, turn)], quirk)
                if what == "turned" and where not in seen:
                    seen.add(where)
                    edge.append((where, so_far + [(n, turn)]))
    return None


def _as_said(done, quirk):
    """What you would have to say, to have that done."""
    if quirk == "late":
        return [(n - 1, turn) for n, turn in done]
    return _as_heard(done, quirk)


def _starts(net):
    """Where people stop to ask, and which way they are facing. They have always just arrived."""
    return [("high", net.ends["high"][0], 1), ("high", net.ends["high"][1], -1), ("west", TOP, 1), ("west", BOTTOM, -1), ("east", TOP, 1), ("east", BOTTOM, -1)]


def _holes(net):
    """Stretches of road that the council could dig up, between one crossroads and the next. None is a stretch that anybody lives on."""
    west, east = net.map.lanes
    y = net.map.road_y
    found = []
    for road, low, high in (("high", west, east), ("west", y[west], BACK_LANE), ("east", y[east], BACK_LANE), ("back", west, east)):
        busy = {at for at, _ in net.turnings[road]} | set(net.beside[road])
        clear = [at for at in range(low + 2, high - 1) if not busy & {at - 1, at, at + 1}]
        if clear:
            found.append((road, clear[len(clear) // 2]))
    return found


def drivers(village, day=None):
    """Today's three, each of them a little harder than the one before."""
    day, net = village.minute // DAY if day is None else day, lanes(village)
    known = net.__dict__.setdefault("known", {})
    if day not in known:
        dice, found, targets = random.Random(f"asking {village.seed} {day}"), [], sorted(net.places)
        loads = dice.sample(range(len(LOADS)), DRIVERS)
        for n in range(DRIVERS):
            quirk = "none" if n == 0 else dice.choice(["mirror", "late"]) if n == 1 else dice.choice(["none", "mirror", "late", "backwards"])
            hole = dice.choice(_holes(net) or [None]) if n == 2 else None
            best = None
            for _ in range(80):
                start, target = dice.choice(_starts(net)), dice.choice([t for t in targets if t not in [f["target"] for f in found]])
                way = shortest(net, start, quirk, target, hole)
                if way is None or not way:
                    continue
                far = abs(len(way) - (2, 2, 3)[n]) * 2 + (quirk == "backwards" and way == way[::-1]) * 3 + (n > 0 and all(t == way[0] for t in way))
                if n == 2 and hole and shortest(net, start, quirk, target) == way:
                    far += 1                             # the hole ought to be in the way
                if best is None or far < best[0]:
                    best = (far, start, target, way)
                if not far:
                    break
            _, start, target, way = best
            thing, colour, says = LOADS[loads[n]]
            found.append(dict(start=start, target=target, quirk=quirk, hole=hole, way=way, thing=thing, colour=colour, says=says, warns=dice.choice(QUIRKS[quirk])))
        known.clear()
        known[day] = found
    return known[day]


def _now(village):
    """What you have told people today. Nothing is written down until you say something."""
    book = village.asking
    if book and book["day"] == village.minute // DAY:
        return book
    book = book or {}
    return dict(day=village.minute // DAY, n=0, told=[], ended=[], found=book.get("found", 0), first=book.get("first", 0), lost=book.get("lost", 0))


def is_open(village):
    return OPENS <= village.minute % DAY < SHUTS


def waiting(village):
    """The driver who is at the side of the road, if there is one."""
    n = _now(village)["n"]
    return drivers(village)[n] if is_open(village) and n < DRIVERS else None


def _whose(village, target):
    """The person that it is for, if anybody lives there."""
    here = sorted((p for p in village.living() if p.home == target and not (p.guest or p.visiting) and village.is_adult(p)), key=lambda p: p.id)
    return random.Random(f"asking {village.seed} {village.minute // DAY} {target}").choice(here) if here else None


def _name(village, key):
    return village.map.places[key]["name"]


def _ending(village, driver, went):
    """What became of them."""
    dice = random.Random(f"asked {village.seed} {village.minute // DAY} {went['what']} {went['where']} {len(went['path'])}")
    thing = driver["thing"]
    if went["what"] == "there":
        return dice.choice(["That’s it. They have gone up the path with {t}, and somebody has put the kettle on.", "They found it. There was a good deal of waving.", "Straight there. They’ve told somebody that the people here are very clever.", "They’ve found {p}, and {t} nearly fits through the door."]).format(t=thing, p=_name(village, went["where"]))
    if went["what"] == "wrong":
        who = _whose(village, went["where"])
        return dice.choice(["They’ve gone to {p}. {a} doesn’t want {t}, but did think about it.", "They’ve got {t} halfway into {p}. {a} has asked them to get it out again.", "That was {p}. {a} gave them a biscuit, and sent them back to you."]).format(p=_name(village, went["where"]), a=who.first if who else "Whoever opened the door", t=thing)
    if went["what"] == "hole":
        return "They’ve come to a hole in the road, with a man in it. He was no help either."
    if went["where"] == "high+":
        return "They’ve gone over the bridge, and nearly got to Hollow Farm. A sheep has turned them round."
    if went["where"] == "high-":
        return "They’ve left the village altogether. They have come back, but only to ask you what you were thinking of."
    if went["where"].startswith("back"):
        return "They got to the end of the back lane, and sat there with the indicator on."
    return "They ran out of road, and carried on for a bit."


def tell(village, program):
    """Give somebody directions, which is a list of [how many, left or right]."""
    if not is_open(village):
        raise ValueError("there is nobody at the side of the road")
    book = _now(village)
    if book["n"] >= DRIVERS:
        raise ValueError("nobody else is lost today, as far as anybody knows")
    driver = drivers(village)[book["n"]]
    if type(program) is not list or not program or any(type(step) is not list or len(step) != 2 or type(step[0]) is not int or not 1 <= step[0] <= FURTHEST or step[1] not in ("left", "right") for step in program):
        raise ValueError("the driver is still waiting for you to say something")
    if len(program) > len(driver["way"]):
        raise ValueError("that is more than the driver can remember")
    went = drive(lanes(village), driver["start"], [tuple(step) for step in program], driver["quirk"], driver["target"], driver["hole"])
    said, there = _ending(village, driver, went), went["what"] == "there"
    book["told"].append(program)
    if there or len(book["told"]) >= GOES:
        book["found"] += there
        book["first"] += there and len(book["told"]) == 1
        book["lost"] += not there
        book["ended"].append(len(book["told"]) if there else 0)
        book["n"] += 1
        book["told"] = []
        who = _whose(village, driver["target"])
        if there and who:
            who.mood += 6
        if not there:
            said += " They’ve decided to ask somebody else."
        if book["n"] == DRIVERS:
            village.asking = book
            _news(village, book, driver, who)
    village.asking = book
    return dict(said=said, went=dict(path=went["path"], what=went["what"], where=went["where"]))


def _news(village, book, driver, who):
    got = sum(1 for e in book["ended"] if e)
    if got == DRIVERS and all(e == 1 for e in book["ended"]):
        text = "Three lost drivers were told the way today, and all three of them got there first time. The council is thinking of taking down the signposts."
    elif got == DRIVERS:
        text = "Three lost drivers were told the way today, and all of them got there in the end. One of them has seen a good deal of the village."
    elif got:
        text = f"Three lost drivers asked the way today, and {'one' if got == 1 else 'two'} of them got there."
    else:
        text = "Three lost drivers asked the way today. They are thought to have formed a club."
    village.tell(text, "village", 4)


def on_the_map(village):
    """Where the van is, for the map: its square, its colour, and which way it is pointing."""
    driver = waiting(village)
    if not driver:
        return None
    road, at, way = driver["start"]
    x, y = lanes(village).squares(road, at, way if 0 < at else -1)[-1]
    return dict(at=[x, y], colour=driver["colour"], thing=driver["thing"], way=[way, 0] if road == "high" else [0, way])


def page(village):
    book, net = _now(village), lanes(village)
    found = dict(open=is_open(village), n=book["n"], of=DRIVERS, ended=book["ended"], goes=GOES - len(book["told"]), told=book["told"], found=book["found"], first=book["first"], lost=book["lost"], furthest=FURTHEST, nth=NTH)
    driver = waiting(village)
    if not driver:
        return found
    who, place = _whose(village, driver["target"]), village.map.places[driver["target"]]
    hole = driver["hole"]
    spots = [to["path"][0] for turnings in net.turnings.values() for to in turnings.values() if "places" in to]
    found["driver"] = dict(thing=driver["thing"], colour=driver["colour"], says=driver["says"], warns=driver["warns"], memory=len(driver["way"]), van=on_the_map(village), target=driver["target"], place=place["name"],
                           who=dict(id=who.id, name=who.name) if who else None, hole=net.squares(*hole, 1)[-1] if hole else None, spots=spots, words=in_words(net, driver["start"], village))
    return found


def in_words(net, start, village):
    """Every road and what is along it, for anybody who would rather read it than look at it."""
    names, both = dict(high="The high street", west="The west lane", east="The east lane", back="The back lane"), []
    aim = dict(high=("east", start[2] if start[0] == "high" else 1), back=("east", 1), west=("south", start[2] if start[0] == "west" else 1), east=("south", start[2] if start[0] == "east" else 1))
    for road in [start[0]] + [r for r in names if r != start[0]]:
        way = aim[road][1]
        going = aim[road][0] if way > 0 else {"east": "west", "south": "north"}[aim[road][0]]
        lines = []
        for turn in ("left", "right"):
            some = [to for (t, side), to in sorted(net.turnings[road].items(), key=lambda item: item[0][0] * way) if side == _side(road, way, turn)]
            lines.append(f"On the {turn}: " + (", ".join(names[to["road"]][0].lower() + names[to["road"]][1:] if "road" in to else " and ".join(_name(village, k) for k in to["places"]) for to in some) or "nothing") + ".")
        doors = [_name(village, k) for at in sorted(net.beside[road], reverse=way < 0) for k in net.beside[road][at]]
        both.append(f"{names[road]}, going {going}. {' '.join(lines)}" + (f" Right beside the road: {', '.join(doors)}." if doors else ""))
    return both
