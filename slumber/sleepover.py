"""The sleepover.

Six children are in sleeping bags on the floor of the hall, and it's gone ten o'clock. You open the door a little way, and everybody
is asleep. They aren't, though. Some of them are only pretending, and how they pretend depends on what they're like. Point at the ones
who are awake, and they'll give in and go to sleep. Point at somebody who really was asleep, and now they're not. Anybody awake who
gets away with it wakes up whoever is next to them, because it's very funny.

If there aren't six children in the village, then some have come over from Upper Muttering, with their own pillows.
"""
import random

from . import resident

DAY = 1440
BEDS, LOOKS, QUICK, STAR = 6, 6, 2, 4        # how many of them, how many times you can look in, how few is good, and how many good nights for the star
YOUNGEST, OLDEST = 5, 13

# How each sort of child pretends, and what you'd see if you stood there for long enough.
AWAKE = {
    "chatty": ("whisper", "Every so often {a}’s lips move, and there’s nobody there to be talking to.", "can’t stop talking, even then"),
    "nosy": ("peek", "{a}’s eyes open, both at once, and then shut again very quickly.", "has to see who’s come in"),
    "kind": ("smile", "{a} is smiling, rather a lot, and it doesn’t go away.", "can’t help smiling"),
    "grumpy": ("scowl", "{a} is frowning with both eyes shut, and breathing through the nose.", "frowns, in case it helps"),
    "shy": ("still", "{a} isn’t moving at all. Nothing is going up, and nothing is going down.", "forgets to breathe"),
    "proud": ("snore", "{a} is snoring, beautifully, and exactly as often as a clock ticks.", "snores much too well"),
    "dreamy": ("stare", "{a} looks at the ceiling for a bit, and then remembers.", "forgets to keep both eyes shut"),
    "tidy": ("straight", "{a} is lying dead straight, with the blanket folded down and both hands on top of it.", "is much too neat"),
    "daring": ("toes", "Something at the far end of {a}’s sleeping bag is waving.", "waves with both feet"),
    "honest": ("says", "“I’m asleep,” says {a}.", "says so"),
    "early": ("wink", "One of {a}’s eyes opens, and looks at the clock.", "wants to know what time it is"),
    "nightowl": ("torch", "There’s a light on inside {a}’s sleeping bag. Now there isn’t.", "has got a torch in there"),
}
# What people do when they really are asleep. Some of it looks very suspicious.
ASLEEP = {
    "breathe": "{a} is breathing in, and then out, and there’s no hurry about it.", "rumble": "{a} is snoring, with long gaps in it, and now and then a whistle.", "dribble": "{a}’s mouth is open. The pillow is going to need a wash.",
    "turn": "{a} turns right over, and takes most of the sleeping bag along.", "bear": "{a} has got hold of a bear by the neck.",
}
GUESTS = ["Barnaby", "Clementine", "Fergus", "Hattie", "Kofi", "Lottie", "Magnus", "Nell", "Otis", "Priya", "Rowan", "Tabitha"]
CAUGHT = ["“How did you know?” says {a}.", "{a} sighs, and turns over, and is asleep before you’ve finished looking.", "{a} says that it wasn’t even pretending, it was practising."]
WOKEN = ["{a} was fast asleep, and isn’t now.", "{a} sits up and says “Is it morning?” It isn’t."]
GIGGLE = "Somebody got away with it. There’s some giggling, and now {a} is awake as well."
GIGGLES = "So is {a}, now."
DONE = {1: "You only had to look in once. They’re all asleep, and you can hear the hall clock.", 2: "That’s all of them, and you only looked in twice. You can go and have a cup of tea."}
SLOW = "They’re all asleep at last. It took {n} goes, and somebody is going to be very bad-tempered at breakfast."
GIVEN_UP = "It’s one in the morning, and you’ve gone to sleep yourself, on a chair, with your coat on. They’ve drawn on you."
STARRED = "There’s been a sleepover at the hall, and people slept at it. That’s the fourth. Nobody can think how it’s done."
NUMBERS = ["no", "one", "two", "three", "four", "five", "six"]


def _book(village):
    return {**dict(number=0, day=-1, now=None, good=0, known={}), **(village.sleepover or {})}


def _children(village):
    today = village.today()
    return [p for p in sorted(village.living(), key=lambda p: p.id) if not (p.you or p.guest or p.visiting) and p.home != "pub" and YOUNGEST <= p.age(today) <= OLDEST]


def _doing(dice, beds):
    """What each of them is up to, this time. Nobody asleep does the same as somebody else, because that would look like a plan."""
    sleeping = list(ASLEEP)
    dice.shuffle(sleeping)
    return [AWAKE[dice.choice(one["traits"])][0] if one["awake"] else sleeping.pop() if sleeping else "breathe" for one in beds]


def begin(village):
    book, day = _book(village), village.minute // DAY
    if book["now"] and not book["now"]["over"]:
        raise ValueError("there’s one going on already, and you’re supposed to be in charge of it")
    if book["day"] == day:
        raise ValueError("one sleepover in a day is enough for anybody")
    dice = random.Random(f"sleepover {village.seed} {book['number']}")
    children = _children(village)
    some = dice.sample(children, min(BEDS, len(children)))
    beds = [dict(id=p.id, first=p.first, name=p.name, traits=list(p.traits), look=None) for p in some]
    called = {p.first for p in village.people.values()}
    for n, first in enumerate(dice.sample([g for g in GUESTS if g not in called], BEDS - len(beds))):
        beds.append(dict(id="", first=first, name=first, traits=dice.sample(sorted(AWAKE), 2), look=dice.randrange(4000)))
    dice.shuffle(beds)
    awake = dice.sample(range(BEDS), 3 if book["number"] < 3 else 4)
    beds = [dict(one, awake=n in awake) for n, one in enumerate(beds)]
    village.sleepover = dict(book, number=book["number"] + 1, day=day, now=dict(number=book["number"], beds=beds, doing=_doing(dice, beds), looks=0, over=False, said=[], last=None))


def point(village, number, looks, who):
    """You've had a good look, and you think that it's these ones."""
    book = _book(village)
    now = book["now"]
    if not now or now["over"] or type(number) is not int or number != now["number"] or type(looks) is not int or looks != now["looks"]:
        raise ValueError("the door has shut again, and you’ll have to have another look")
    if type(who) is not list or any(type(n) is not int or not 0 <= n < BEDS for n in who) or len(set(who)) != len(who):
        raise ValueError("there’s nobody in that one")
    if not who:
        raise ValueError("somebody in there is awake. You can hear it")
    dice = random.Random(f"giggling {village.seed} {number} {looks}")
    beds, said, known = [dict(one) for one in now["beds"]], [], {k: list(v) for k, v in book["known"].items()}
    missed = [n for n, one in enumerate(beds) if one["awake"] and n not in who]
    for n in sorted(who):
        one = beds[n]
        if one["awake"]:
            one["awake"] = False
            said.append(dice.choice(CAUGHT).format(a=one["first"]))
            if one["id"]:
                known[one["id"]] = sorted({*known.get(one["id"], []), now["doing"][n]})
                p = village.people.get(one["id"])
                if p and p.alive:
                    resident.noticed(village, p, 1, "{me} could tell that I wasn’t asleep")
        else:
            one["awake"] = True
            said.append(dice.choice(WOKEN).format(a=one["first"]))
    for n in missed:
        near = [m for m in (n - 1, n + 1) if 0 <= m < BEDS and not beds[m]["awake"] and m not in who]
        if near:
            m = dice.choice(near)
            beds[m]["awake"] = True
            said.append((GIGGLES if any("giggling" in line for line in said) else GIGGLE).format(a=beds[m]["first"]))
    if missed and not any("giggling" in line for line in said):
        said.append("There’s some giggling. You haven’t got all of them.")
    looks, good = looks + 1, book["good"]
    asleep = not any(one["awake"] for one in beds)
    over = asleep or looks >= LOOKS
    if over:
        said.append(DONE.get(looks, SLOW.format(n=NUMBERS[looks])) if asleep else GIVEN_UP)
        if asleep and looks <= QUICK:
            good += 1
            if good == STAR:
                village.tell(STARRED, "village", 3, [])
    last = dict(who=sorted(who), doing=now["doing"], awake=[one["awake"] for one in now["beds"]])
    village.sleepover = dict(book, good=good, known={k: v for k, v in known.items() if k in village.people and village.people[k].alive},
                             now=dict(now, beds=beds, doing=_doing(dice, beds), looks=looks, over=over, said=said, last=last))


def tally(village):
    good = _book(village)["good"]
    return good, good >= STAR


def page(village):
    book = _book(village)
    now, people = book["now"], village.people
    good, star = tally(village)
    lines = {**ASLEEP, **{how: says for how, says, _ in AWAKE.values()}}
    habits = {how: habit for how, _, habit in AWAKE.values()}
    if now:
        now = dict(number=now["number"], looks=now["looks"], over=now["over"], said=now["said"],
                   beds=[dict(id=one["id"], first=one["first"], look=one["look"], doing=how, says=lines[how].format(a=one["first"])) for one, how in zip(now["beds"], now["doing"])],
                   last=now["last"] and dict(who=now["last"]["who"], awake=now["last"]["awake"]))
    return dict(now=now, good=good, star=star, need=STAR, quick=QUICK, most=LOOKS, ready=book["day"] != village.minute // DAY, known=[dict(id=i, first=people[i].first, name=people[i].name, how=[habits[h] for h in how]) for i, how in sorted(book["known"].items()) if i in people])
