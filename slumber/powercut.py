"""
The night the lights went out.

On one evening in each winter the electricity goes off at seven. There are two
things to do about it. One is to help the man from the electricity board, who
is on the telephone, and who needs somebody to look at a plan of the wires. The
other is to go to the pub, where there are candles, and a story is going round
the table. It comes back by itself at ten, whatever anybody does.
"""
import random
from datetime import date, timedelta

from . import almanac

DAY = 1440
OUT, BACK = 19 * 60, 22 * 60
SIZE = 5                              # the plan is this many squares each way
MIDDLE = SIZE * SIZE // 2             # where the electricity comes in
NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
STEPS = {NORTH: (0, -1), EAST: (1, 0), SOUTH: (0, 1), WEST: (-1, 0)}
OPPOSITE = {NORTH: SOUTH, SOUTH: NORTH, EAST: WEST, WEST: EAST}
COMPANY = 14                          # how many the pub has candles for
AT_HOME = ["looking for the candles", "sitting in the dark, and quite enjoying it", "making toast on the fire",
           "telling everybody not to open the freezer", "doing shadow rabbits on the wall", "looking for the other sock"]

MOODS = ("eerie", "daft", "tender")
SUITS = dict(eerie=("dreamy", "nightowl", "shy", "grumpy", "poetry", "bell-ringing", "metal detecting", "birdwatching"),
             daft=("chatty", "daring", "nosy", "proud", "darts", "cribbage", "vegetables", "fishing"),
             tender=("kind", "honest", "tidy", "early", "knitting", "baking", "painting", "model trains"))

# The story, one part at a time. {h} is whoever it is about, and {t} is what they met. Any part has to follow any other.
WHO = dict(
    eerie=[("lamplighter", "There was once a lamplighter who lit every lamp in the valley but one, and would never say which."),
           ("doctor", "There was once a doctor who was sent for, one winter, by somebody who had been dead since the autumn."),
           ("clockmender", "There was once a clockmender who could stop any clock by looking at it, and who tried not to look at people."),
           ("sexton", "There was once a sexton who counted the graves every night, and one night there was one too many.")],
    daft=[("baker", "There was once a baker who was so short-sighted that they iced a hat, and sold it."),
          ("burglar", "There was once a burglar who was afraid of the dark, and so only ever went out at lunchtime."),
          ("admiral", "There was once an admiral who was seasick in the bath."),
          ("piano tuner", "There was once a piano tuner who had only ever met one piano, and had not got on with it.")],
    tender=[("postie", "There was once a postie who had carried ten thousand letters, and had never been sent one."),
            ("shepherd", "There was once a shepherd who knew every sheep by name, and spoke to nobody else from one year to the next."),
            ("lighthouse keeper", "There was once a lighthouse keeper who could see a village across the water, and knew which light was whose."),
            ("toymaker", "There was once a toymaker who made a toy for every child in the valley, and always one extra, just in case.")])
WHAT = dict(
    eerie=[("lantern", "And there in the road was a lantern, burning, at about the height of a hand, with nobody holding it."),
           ("black dog", "And there in the road was a black dog, the size of a calf, and the moon shone straight through it."),
           ("coach", "And there in the road was a coach, with four horses and no driver, and the door was open."),
           ("stranger", "And there in the road was a stranger in a wet coat, though it had not rained for a month.")],
    daft=[("goose", "And there in the road was a goose in a waistcoat, looking at its watch."),
          ("pig", "And there in the road was a pig, coming the other way, on a bicycle."),
          ("ghost", "And there in the road was a ghost, who had forgotten what it was supposed to be haunting."),
          ("trombone", "And there in the road was a trombone, playing itself, and not well.")],
    tender=[("robin", "And there in the road was a robin, half frozen, with its feathers all on end."),
            ("old dog", "And there in the road was a very old dog, sitting as if it had been told to wait."),
            ("snowman", "And there in the road was a snowman, wearing somebody’s good scarf."),
            ("fiddler", "And there in the road was a fiddler, quite lost, and playing to keep warm.")])
PARTS = [
    WHO,
    dict(eerie=["One night, when there was no wind at all, every door in the lane blew open.",
                "One night {h} heard footsteps behind, and they stopped whenever {h} stopped, but one step late.",
                "One night there was a knock. It came from inside the cupboard. So {h} went out.",
                "One night {h} looked in the mirror, and the mirror looked first."],
         daft=["One night {h} set out for the next village in the wrong boots, which belonged to two different people.",
               "One night {h} woke up to find that the bed was in the duck pond, and waded home.",
               "One night {h} swore never to eat cheese again, had one last piece, and went for a walk.",
               "One night {h} had a bet on with the vicar, and it concerned a wheelbarrow."],
         tender=["One night it snowed, and there was only one set of footprints in the whole lane, and {h} followed them.",
                 "One night {h} laid the table for two, out of habit, and went and stood at the gate.",
                 "One night {h} put a candle in the window, in case it was any use to anybody, and went out to see how it looked.",
                 "One night {h} found a letter behind the clock, forty years old, and never opened, and set off to answer it."]),
    WHAT,
    dict(eerie=["{t} did not move. But each time that {h} blinked, {t} was nearer.",
                "And {t} said {h}’s name, very quietly, the way that only {h}’s mother ever had.",
                "{t} turned round, and went up the hill to the house where nobody lives, and there was a light on.",
                "“You are late,” said {t}. “We buried you on Tuesday.”"],
         daft=["“Thank goodness,” said {t}. “Do you know anything about plumbing?”",
               "{t} asked the way to Swindon, was told it, and burst into tears.",
               "{t} wanted to sell {h} a carpet, and had it there, and would not be told.",
               "{t} had only come about the drains."],
         tender=["{t} had been waiting there for eleven years, and asked whether it was still Thursday.",
                 "{t} had nowhere to go, and was trying to look as if that was the idea.",
                 "“I used to live here,” said {t}. “I only came to see whether the lamps were lit.”",
                 "{t} had brought back something that {h} lost as a child, and had been too shy to knock."]),
    dict(eerie=["So {h} followed, and behind them the lights of the village went out, one at a time.",
                "{h} ran, and ran, and came round the corner, and there was {t} again.",
                "{h} reached out to {t}, and there was nothing there but the cold.",
                "{h} looked down, and there was only one shadow between the two of them."],
         daft=["{h} hit {t} with a marrow, and apologised, and then did it again.",
               "{h} said that it had been lovely, but that there was something in the oven, and climbed over a hedge into another hedge.",
               "So they had a cup of tea about it, out of the only hat they had.",
               "{h} took it to the parish council, which formed a sub-committee, which is still meeting."],
         tender=["{h} had one good coat, and put it round {t}, and said that it had never fitted anyway.",
                 "{h} did not say anything, but moved up, and they sat there together until it got light.",
                 "“You had better come in,” said {h}. “There is soup. There is always too much soup.”",
                 "{h} took {t} home, and lit every lamp in the house, so that it could be seen from the hill."]),
    dict(eerie=["In the morning the door was open, and there were two cups on the table, still warm. That was a hundred years ago. They are still warm.",
                "And {h} was never seen again, except on nights like this one, and only ever by whoever is sitting nearest the door.",
                "And if you go up there now you can hear {h}, counting. It is always the number of people in the room.",
                "And that is why nobody ever sits in that chair. No, the one that you are in."],
         daft=["They were each fined four shillings, and {t} was sick in the magistrate’s hat.",
               "And that is why you can’t get a decent sausage in this village to this day.",
               "And it turned out to have been a Wednesday all along.",
               "They opened a tea shop together, and it was closed within a fortnight, by the fire brigade."],
         tender=["And after that there were two sets of footprints in the lane, every winter, for as long as anybody can remember.",
                 "They are both in the churchyard now, side by side, and whoever does the flowers does both.",
                 "And after that there was always a light in that window. My gran saw it. I have seen it.",
                 "And {h} never laid the table for one again."]),
]
ENDED = dict(eerie="Nobody said anything for some time. Then everybody decided to walk home together, including the people who live next door.",
             daft="{a} laughed so much that a candle went out, and it was the wrong end of {b} that found it.",
             tender="There was something in everybody’s eye. {a} said that it was the candles, and {b} said yes, it must be.",
             mixed="Then there was an argument about what sort of story it had been, and {a} and {b} are still having it.")


def night(seed, year):
    """The evening on which it happens, which is never one with something else on."""
    first, free = date(year, 1, 8), []
    for n in range(66):
        day = first + timedelta(days=n)
        if day.weekday() < 5 and not any(e["end"] > 17 * 60 for e in almanac.events_on(day)):
            free.append(day)
    return random.Random(f"power cut {seed} {year}").choice(free)


# -- the plan of the wires ------------------------------------------------------
def _next_to(n, way):
    x, y = n % SIZE + STEPS[way][0], n // SIZE + STEPS[way][1]
    return y * SIZE + x if 0 <= x < SIZE and 0 <= y < SIZE else None


def turned(tile, times=1):
    """A quarter of a turn to the right, so many times."""
    for _ in range(times):
        tile = tile << 1 & 15 | tile >> 3
    return tile


def live(tiles):
    """The squares that the electricity gets to."""
    found, todo = {MIDDLE}, [MIDDLE]
    while todo:
        n = todo.pop()
        for way in STEPS:
            other = _next_to(n, way)
            if tiles[n] & way and other is not None and other not in found and tiles[other] & OPPOSITE[way]:
                found.add(other)
                todo.append(other)
    return sorted(found)


def lay_the_wires(village, dice):
    """Wires that go everywhere and never in a circle, and then every square is turned round. Also which end goes to whom."""
    tiles, reached = [0] * SIZE * SIZE, [MIDDLE]
    while len(reached) < len(tiles):
        if not any(bin(tiles[n]).count("1") < 3 and _next_to(n, way) not in reached + [None] for n in reached for way in STEPS):
            tiles, reached = [0] * SIZE * SIZE, [MIDDLE]      # it has painted itself into a corner, so start again
        n, way = dice.choice(reached), dice.choice(list(STEPS))
        other = _next_to(n, way)
        if other is None or other in reached or bin(tiles[n]).count("1") > 2:
            continue
        tiles[n] |= way
        tiles[other] |= OPPOSITE[way]
        reached.append(other)
    ends = [n for n, tile in enumerate(tiles) if tile in STEPS and n != MIDDLE]
    places = [key for key, place in village.map.places.items() if not place["outdoors"]]
    dice.shuffle(places)
    goes = {str(n): places[i::len(ends)] for i, n in enumerate(ends)}
    while True:
        mixed = [turned(tile, dice.randrange(4)) for tile in tiles]
        if len(live(mixed)) < 5:
            return mixed, goes


def turn(village, n):
    """You have told the man on the telephone to turn one of them round."""
    it = current(village)
    if not it or it["fixed"]:
        raise ValueError("the lights are on")
    if type(n) is not int or not 0 <= n < SIZE * SIZE:
        raise ValueError("that isn’t on the plan")
    before = set(powered(village))
    it["tiles"][n] = turned(it["tiles"][n])
    it["turns"] += 1
    now = powered(village)
    fresh = [village.place_name(k) for k in now if k not in before]
    if len(live(it["tiles"])) == SIZE * SIZE:
        it["fixed"], it["yours"] = village.minute, True
        rest = " In the pub, somebody turned them off again, because of the story." if it["event"] and not it["done"] else ""
        village.tell(f"The lights came back on at {village.clock(village.minute)}, and everybody said “Ooh”.{rest}", "village", 5)
    return dict(fresh=fresh, live=live(it["tiles"]), turns=it["turns"], lit=len(now), fixed=bool(it["fixed"]))


# -- the evening ------------------------------------------------------------------
def current(village):
    return village.powercut["now"] if village.powercut else None


def is_out(village):
    it = current(village)
    return bool(it) and not it["fixed"]


def powered(village):
    """The places that have their lights back."""
    it = current(village)
    return [k for n in live(it["tiles"]) for k in it["goes"].get(str(n), [])] if it else []


def _parts_offered(village, it):
    """Three people who have each thought of what happens next, and each of them has a different sort of story in mind."""
    part, told = len(it["story"]), [line["who"] for line in it["story"]]
    dice = random.Random(f"story {village.seed} {it['day']} {part}")
    here = [p for p in village.living() if p.place == "pub" and village.is_adult(p) and not p.you]
    last = told[-1:]
    if len([p for p in here if p.id not in last]) < 3:
        here = [village.people[i] for i in it["event"]["going"] if village.people[i].alive and not village.people[i].you]
    fresh = [p for p in here if p.id not in told]
    here, offers = fresh if len(fresh) >= 3 else [p for p in here if p.id not in last], []
    for mood in dice.sample(MOODS, 3):
        def fit(p):
            return (sum(t in SUITS[mood] for t in p.traits) * 2 + (p.hobby in SUITS[mood]), dice.random())
        who = max(here, key=fit)
        here = [p for p in here if p is not who]
        offers.append(dict(who=who.id, mood=mood, line=dice.randrange(len(PARTS[part][mood]))))
    return offers


def _words(it, part, mood, line):
    said = PARTS[part][mood][line]
    if type(said) is tuple:
        return said[1]
    said = said.format(h="the " + it["hero"], t="the " + it["thing"])
    return said[0].upper() + said[1:] if said[0] != "“" else said


def _tell(village, it, offer):
    part, mood, line = len(it["story"]), offer["mood"], offer["line"]
    if part in (0, 2):
        it["hero" if part == 0 else "thing"] = PARTS[part][mood][line][0]
    it["story"].append(dict(who=offer["who"], mood=mood, text=_words(it, part, mood, line)))
    if len(it["story"]) < len(PARTS):
        it["offers"] = _parts_offered(village, it)
        return
    it["offers"], it["done"] = [], village.minute
    moods = [s["mood"] for s in it["story"]]
    top = max(MOODS, key=moods.count)
    it["sort"] = top if moods.count(top) >= 4 else "mixed"
    tellers = [village.people[i] for i in dict.fromkeys(s["who"] for s in it["story"])]
    dice = random.Random(f"story over {village.seed} {it['day']}")
    a, b = dice.sample(tellers, 2)
    it["said"] = ENDED[it["sort"]].format(a=a.first, b=b.first)
    end = tellers[-1]
    for p in (village.people[i] for i in it["event"]["going"]):
        if p.alive and p is not end:
            p.mood += 6
            village.recall(p, end, 6, f"{end.first} finished the story, on the night that the lights went out")


def choose(village, part, n):
    """You have nodded to one of the three of them."""
    it = current(village)
    if not it or not it["event"]:
        raise ValueError("nobody is telling a story just now")
    if it["done"]:
        raise ValueError("the story is over")
    if type(part) is not int or part != len(it["story"]) or type(n) is not int or not 0 <= n < len(it["offers"]):
        raise ValueError("somebody else has started already")
    _tell(village, it, it["offers"][n])


def title(it):
    return f"The {it['hero'].title()} and the {it['thing'].title()}" if it["thing"] else ""


def _out(village):
    """Seven o'clock, and that is that."""
    today = village.today()
    dice = random.Random(f"wires {village.seed} {today.isoformat()}")
    tiles, goes = lay_the_wires(village, dice)
    awake = [p for p in village.living() if p.place and not p.guest and p.activity != "asleep"]
    grown = [p for p in awake if village.is_adult(p) and not p.you and p.bed * 60 > OUT + 60]
    going = [p for p in grown if p.place == "pub" or p.job == "publican"]
    rest = [p for p in grown if p not in going]
    dice.shuffle(rest)
    going += rest[:max(0, COMPANY - len(going))]
    village.powercut = village.powercut or dict(now=None, past=[])
    it = village.powercut["now"] = dict(day=village.minute // DAY, tiles=tiles, goes=goes, turns=0, fixed=0, yours=False, event=None,
                                        story=[], offers=[], hero="", thing="", done=0, sort="", said="")
    if len(going) >= 4:
        it["event"] = dict(key="candles", name="a story by candlelight", place="pub", start=OUT, end=BACK, keen=0.5, grand=False,
                           going=[p.id for p in going])
        village.events.append(it["event"])
    for p in awake:                          # whatever they were doing, they have stopped
        if p.place == p.home or p in going:
            p.until = village.minute
    village.tell("All the lights have gone out. There are candles at the pub, and somebody has started a story.", "village", 6)
    if it["event"]:
        it["offers"] = _parts_offered(village, it)


def _back(village):
    """Ten o'clock. It comes back by itself, as it always does, and the story is finished one way or another."""
    it = current(village)
    if not it["fixed"]:
        it["fixed"] = village.minute
        village.tell("The lights came back on by themselves at ten. The man from the electricity board said that he had been about to do that.", "village", 4)
    dice = random.Random(f"their own way {village.seed} {it['day']}")
    yours = bool(it["done"])
    while it["event"] and not it["done"]:
        _tell(village, it, dice.choice(it["offers"]))
    today = village.date_of(it["day"] * DAY)
    kept = dict(year=today.year, day=f"{today:%A} {today.day} {today:%B}", fixed=village.clock(it["fixed"]), yours=it["yours"], turns=it["turns"],
                title=title(it), said=it["said"], sort=it["sort"], thing=it["thing"], chosen=yours,
                story=[dict(id=s["who"], name=village.people[s["who"]].name, text=s["text"]) for s in it["story"]])
    village.powercut["past"] = (village.powercut["past"] + [kept])[-10:]
    village.powercut["now"] = None
    if kept["title"]:
        village.tell(f"The story in the pub was called {kept['title']}. {kept['said']}", "gossip", 4)


def watch(village):
    """Called every minute."""
    now = village.minute % DAY
    if now == OUT and village.today().month < 4 and not current(village) and village.today() == night(village.seed, village.today().year):
        _out(village)
    elif current(village) and (now >= BACK or village.minute // DAY != current(village)["day"]):
        _back(village)


def on_the_map(village):
    it = current(village)
    return dict(out=is_out(village), power=powered(village) if is_out(village) else [], story=bool(it and it["event"] and not it["done"]),
                past=bool(village.powercut and village.powercut["past"]))


def page(village):
    it = current(village)
    past = list(reversed(village.powercut["past"])) if village.powercut else []
    if not it:
        return dict(on=False, past=past)
    seen, lit = powered(village), live(it["tiles"])
    offers = []
    for n, o in enumerate(it["offers"]):
        p = village.people[o["who"]]
        offers.append(dict(n=n, id=p.id, first=p.first, text=_words(it, len(it["story"]), o["mood"], o["line"])))
    return dict(on=True, out=not it["fixed"], fixed=village.clock(it["fixed"]) if it["fixed"] else "", past=past, tiles=it["tiles"], live=lit, size=SIZE,
                middle=MIDDLE, turns=it["turns"], ends={n: [village.place_name(k) for k in keys] for n, keys in it["goes"].items()},
                lit=len(seen), places=sum(len(k) for k in it["goes"].values()), clear=village.sky() == "clear",
                story=[dict(id=s["who"], first=village.people[s["who"]].first, text=s["text"]) for s in it["story"]], offers=offers, part=len(it["story"]),
                parts=len(PARTS), title=title(it), thing=it["thing"], telling=bool(it["event"]), done=bool(it["done"]), said=it["said"], sort=it["sort"],
                room=[i for i in (it["event"] or {"going": []})["going"] if village.people[i].alive])
