"""
The outing to the seaside, on the last Monday in August.

A coach leaves the green at nine, and anybody who wants to go is on it. They aren't in the
village at all until they get back, so nobody at home will see them or talk to them, but they
do talk to each other.

When it is time to go home, six of them are missing. They are on the beach somewhere, in among
a hundred and sixty people whom nobody knows. Each of them will be doing whatever they like
best, and wearing what they always wear. There are two people near enough like each of them to
be embarrassing, but nobody is wearing the same coat and hat and doing the same thing.

It uses dice of its own, so nothing else depends on it.
"""
import random
from datetime import date, timedelta

from . import resident, words

DAY = 1440
OFF, HOME = 9 * 60, 18 * 60              # when the coach goes, and when it gets back
ARRIVED = 10 * 60 + 20
MISSING = 6
OPEN = 3                                 # days, and the last two are only a photograph
WIDE, HIGH, SHORE = 2200, 400, 330       # the beach, in dots, and where the sea starts
SAND, SEA = 138, 26                      # how many people are on each
RESORTS = ["Wexcombe-on-Sea", "Great Shivering", "Paddling Regis", "Cold Haven", "Sandy Bottom", "Little Donkey Bay", "Saltby-next-the-Drain"]

# Things that nobody can stand in front of or behind: what, where the middle of the bottom of it is, how wide and how high.
THINGS = [("huts", 240, 206, 300, 40), ("punch", 610, 232, 62, 60), ("tea", 890, 214, 110, 45), ("helter", 1240, 226, 92, 60), ("donkeys", 1560, 296, 150, 46), ("boat", 1900, 238, 110, 40)]

# What each hobby turns into at the seaside, and what somebody will tell you about it.
DOING = {
    "vegetables": ("dig", "Digging. It’s a trench, I think. Nobody had asked for one."),
    "fishing": ("rod", "In the sea up to the ankles, with a rod. There was nothing on the end of it."),
    "birdwatching": ("glasses", "Looking at a seagull through binoculars. It was looking back."),
    "bell-ringing": ("kite", "Flying a kite. I think that it’s the pulling."),
    "darts": ("tin", "Throwing pebbles at a tin can, from exactly seven foot nine and a quarter."),
    "painting": ("easel", "Painting. There’s a whole sea there, and it was a picture of a pond."),
    "knitting": ("knit", "In a deckchair, knitting. It had got as far as the sand."),
    "baking": ("castle", "Making sandcastles, and testing them with a skewer."),
    "model trains": ("train", "Building a railway station out of sand. The 2.15 was late."),
    "metal detecting": ("detect", "Going up and down with that metal detector. It found the deckchairs."),
    "poetry": ("paddle", "Standing in the sea with no socks on, and sighing."),
    "cribbage": ("cards", "Playing patience on an upturned bucket, and accusing it of something."),
}
IN_THE_SEA = ("rod", "paddle")
IDLE = ["stand", "ice", "chair", "read", "ball", "towel"]
STRANGERS = ["That’s nobody you know. They would like you to hold their ice cream.", "That’s somebody else. They wave back anyway.", "A stranger. They have been called worse, they say, and by people they know.", "No. But they have lost somebody as well, if you happen to see a man with a bucket.",
             "It’s nobody from the village. They ask whether you’re the donkey man.", "Not one of yours. They’ve come here every year since 1974, and tell you about most of them.", "Wrong person. They’re very nice about it.", "That isn’t anybody. Well, it is, but not anybody that you’re looking for."]
TALK = [["There’s sand in my shoes, {b}.", "There’s sand in my sandwiches.", "Well, {a}, there would be. It’s in the name."],
        ["Did you go in the sea, {b}?", "I went up to it.", "And?", "It came at me, {a}."],
        ["I’ve still got sand in everything.", "It’s good for you, {a}.", "Not in a kettle, it isn’t."]]


def is_the_day(day):
    """The last Monday in August."""
    return day.month == 8 and day.weekday() == 0 and day.day >= 25


def the_day(year):
    last = date(year, 8, 31)
    return last - timedelta(days=last.weekday())


def current(village):
    return village.seaside["now"] if village.seaside else None


def resort(village, year):
    return RESORTS[(village.seed + year) % len(RESORTS)]


def _outing(village):
    return next((e for e in village.events if e["key"] == "seaside"), None)


def begin(village, going):
    """Who is really going. Nobody small goes without somebody to hold on to, and nobody small is left behind."""
    today, people = village.today(), village.people
    going = [i for i in going if not (people[i].you or people[i].guest or people[i].visiting) and people[i].job != "farmer"]
    grown = {i for i in going if village.is_adult(people[i])}
    children = [p.id for p in village.living() if p.age(today) < 16 and any(parent in grown for parent in p.parents)]
    alone = {p.id for p in village.living() if p.age(today) < 16} - set(children)
    return [i for i in going if i not in alone] + [i for i in children if i not in going]


def on_the_coach(village, person):
    """Whether somebody ought to be on it, or getting on it, or at the other end."""
    trip = _outing(village)
    return trip if trip and trip["start"] - 25 <= village.minute % DAY < trip["end"] - 5 and person.id in trip["going"] else None


def away(village):
    """Everybody who isn’t in the village, because they are at the seaside. Those who are late have to run for it."""
    trip, time = _outing(village), village.minute % DAY
    if not trip or not OFF + 5 <= time < HOME - 5:
        return frozenset()
    return frozenset(i for i in trip["going"] if village.people[i].alive and village.people[i].place == trip["place"])


# -- the beach -------------------------------------------------------------------------------
def _beach(dice, missing):
    """Everybody on it, as [x, y, coat, hat, height, age, whose face, what they are doing, which way they face]. The missing are (coat, hat, height, age, face, doing)."""
    crowd, taken = [], []

    def somewhere(sea):
        """A place with enough room round it."""
        for tries in range(4000):
            x, y = dice.randint(26, WIDE - 26), dice.randint(SHORE + 14, HIGH - 8) if sea else dice.randint(186, SHORE - 8)
            if any(abs(x - tx) < w / 2 + 20 and ty - h < y < ty + 12 for _, tx, ty, w, h in THINGS):
                continue
            room = 1 if tries < 3000 else .7
            if all(abs(x - a) > 34 * room or abs(y - b) > 25 * room for a, b in taken):
                break
        taken.append((x, y))
        return x, y

    def put(coat, hat, height, age, face, doing):
        x, y = somewhere(doing in IN_THE_SEA)
        crowd.append([x, y, coat, hat, height, age, face, doing, dice.choice([-1, 1])])

    coats, wearing = list(words.COATS), {(m[0], m[1], m[5]) for m in missing}
    for one in missing:
        put(*one)
    for coat, hat, height, age, _, doing in missing:
        # Two who are nearly right, and one who is dressed right, but wouldn’t be seen dead doing that.
        other_coat, other_hat = dice.choice([c for c in coats if (c, hat, doing) not in wearing]), dice.choice([h for h in words.HATS if (coat, h, doing) not in wearing])
        put(other_coat, hat, height, age, 5000 + len(crowd), doing)
        put(coat, other_hat, height, age, 5000 + len(crowd), doing)
        put(coat, hat, height, age, 5000 + len(crowd), dice.choice(IDLE))
    everything = [d for d, _ in DOING.values()]
    while len(crowd) < SAND + SEA:
        sea = sum(c[7] in IN_THE_SEA for c in crowd) < SEA
        doing = dice.choice(IN_THE_SEA) if sea else dice.choice(IDLE * 3 + [d for d in everything if d not in IN_THE_SEA])
        coat, hat = dice.choice(coats), dice.choice(words.HATS)
        if (coat, hat, doing) not in wearing:
            put(coat, hat, dice.choice(words.HEIGHTS), dice.choice([7, 9, 12, 24, 35, 44, 52, 66, 73]), 5000 + len(crowd), doing)
    order = list(range(len(crowd)))
    dice.shuffle(order)
    return [crowd[n] for n in order], [order.index(n) for n in range(len(missing))]


def _arrive(village):
    today, out = village.today(), sorted(away(village))
    dice = random.Random(f"seaside {village.seed} {today.year}")
    able = [p for p in (village.people[i] for i in out) if p.age(today) >= 8 and p.hobby in DOING]
    dice.shuffle(able)
    missing, dressed = [], set()
    for p in able:
        if p.hobby not in {m.hobby for m in missing} and (p.coat, p.hat) not in dressed:
            missing.append(p)
            dressed.add((p.coat, p.hat))
    missing = missing[:MISSING]
    if len(missing) < 3 or len(out) < 8:
        return                                   # not enough people to lose any
    crowd, where = _beach(dice, [(p.coat, p.hat, p.height, p.age(today), int(p.id[1:]), DOING[p.hobby][0]) for p in missing])
    rest = [i for i in out if i not in {p.id for p in missing}]
    dice.shuffle(rest)
    telling = [i for i in rest if village.people[i].age(today) >= 8] or rest
    village.seaside = village.seaside or dict(now=None, past=[])
    village.seaside["now"] = dict(year=today.year, day=village.minute // DAY, resort=resort(village, today.year), crowd=crowd, found=[], tries=0, told=False, grey=village.sky() not in ("clear", "wind"),
                                  missing=[dict(who=p.id, at=at, hobby=p.hobby, says=telling[n % len(telling)]) for n, (p, at) in enumerate(zip(missing, where))], waiting=rest[:9])


def watch(village):
    """Every ten minutes."""
    now, today = current(village), village.today()
    if now and village.minute // DAY >= now["day"] + OPEN:
        village.seaside["now"] = now = None
    if not now and is_the_day(today) and ARRIVED <= village.minute % DAY < HOME - 60:
        _arrive(village)


def _names(people):
    names = [p.name for p in people]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def result(village):
    """What was said about it when the coach got back."""
    now = current(village)
    if not now or now["day"] != village.minute // DAY or now["told"]:
        return None
    now["told"] = True
    lost = [village.people[m["who"]] for m in now["missing"] if m["who"] not in now["found"]]
    village.seaside["past"].append(dict(year=now["year"], resort=now["resort"], lost=len(lost), many=len(now["missing"])))
    del village.seaside["past"][:-20]
    if not lost:
        return f"The coach is back from {now['resort']}, with everybody on it, and most of the beach.", [village.people[m["who"]] for m in now["missing"]]
    return f"The coach is back from {now['resort']}. It had to wait for {_names(lost)}, {'who was' if len(lost) == 1 else 'who were'} on the beach all the time.", lost


def find(village, at):
    """You have pointed at somebody."""
    now = current(village)
    if not now:
        raise ValueError("nobody is at the seaside")
    if type(at) is not int or not 0 <= at < len(now["crowd"]):
        raise ValueError("there is nobody there")
    if len(now["found"]) == len(now["missing"]):
        raise ValueError("everybody is on the coach, and it would like to go")
    now["tries"] += 1
    one = next((m for m in now["missing"] if m["at"] == at), None)
    if not one:
        return STRANGERS[at % len(STRANGERS)]
    p = village.people[one["who"]]
    if p.id in now["found"]:
        now["tries"] -= 1
        raise ValueError(f"{p.first} is coming, and is just getting the sand off")
    now["found"].append(p.id)
    resident.noticed(village, p, 8, f"{{me}} found {p.first} on the beach, with the coach about to go")
    left = len(now["missing"]) - len(now["found"])
    if left:
        return f"That’s {p.first}! {left} more to find."
    return f"That’s {p.first}, and that’s everybody. You asked {now['tries'] - len(now['missing'])} people who had never heard of you." if now["tries"] > len(now["missing"]) + 1 else f"That’s {p.first}, and that’s everybody. You hardly had to ask anybody else at all."


def talk(village):
    now = current(village)
    return TALK if now and now["told"] else []


# -- for the browser -------------------------------------------------------------------------
def on_the_map(village):
    trip, time = _outing(village), village.minute % DAY
    if not trip:
        return None
    return dict(away=sorted(away(village)), coach=OFF - 40 <= time < OFF + 5 or HOME - 5 <= time < HOME + 40)


def page(village):
    now, book = current(village), village.seaside or {}
    found = dict(on=bool(now), past=book.get("past", [])[::-1])
    if not now:
        trip = _outing(village)
        return dict(found, resort=resort(village, village.today().year), soon=bool(trip) and village.minute % DAY < ARRIVED + 10)

    def person(i):
        p = village.people[i]
        return dict(id=p.id, name=p.name, first=p.first, coat=p.coat, hat=p.hat, height=p.height, age=p.age(village.today()))

    found.update(resort=now["resort"], year=now["year"], wide=WIDE, high=HIGH, shore=SHORE, things=[list(t) for t in THINGS], crowd=now["crowd"], grey=now["grey"], home=now["told"], tries=now["tries"], waiting=[person(i) for i in now["waiting"]],
                 missing=[dict(person(m["who"]), says=DOING[m["hobby"]][1], by=village.people[m["says"]].first, found=m["who"] in now["found"], at=m["at"] if m["who"] in now["found"] else None) for m in now["missing"]])
    return found
