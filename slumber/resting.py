"""Anybody who has died, and the people who remember them.

When somebody dies, the village lets go of most of what it knew about them (see sim._farewell). Just before that, this makes a note of who was
fondest of them, and why. Those are the people who come on a Sunday afternoon, with flowers.

You can choose what goes on the stone, and you can bring flowers yourself.
"""
import random

from . import ghosts, resident, seaside, visiting, words
from .villagesign import SPELLING

DAY, SUNDAY = 1440, 6
FOND = 25                      # how much somebody has to have liked them, to be asked
FEW = 4
HOURS = (14 * 60, 17 * 60)     # when people come, on a Sunday
FRESH = 12                     # how many days flowers last
LONGEST = 60
TAKING = "taking some flowers to {first}"
YOURS = "{me} left {flowers} for {p}"

# What's out, a month at a time. The one that isn't a flower does for any time of year.
FLOWERS = {"snowdrops": ("some snowdrops", (1, 2)), "daffodils": ("some daffodils", (3, 4)), "tulips": ("some tulips", (4, 5)), "sweetpeas": ("some sweet peas", (6, 7)), "roses": ("some roses", (6, 7, 8, 9)),
           "sunflower": ("a sunflower", (8, 9)), "dahlias": ("some dahlias", (9, 10)), "asters": ("some Michaelmas daisies", (10, 11)), "holly": ("some holly", (12, 1)), "jar": ("a jar of whatever’s in the hedge", tuple(range(1, 13)))}
# For the stone, by what they were like.
STONE = {"chatty": "There’s more, but it wouldn’t fit", "nosy": "Now knows", "kind": "Never asked for the ladder back", "grumpy": "Said that it would rain", "shy": "Please don’t make a fuss", "proud": "As previously mentioned",
         "dreamy": "Only looking at something", "tidy": "Left everything where it should be", "daring": "Went first", "honest": "Said so at the time", "early": "Couldn’t wait", "nightowl": "Let them sleep"}
HOBBY = {"vegetables": "Back in the ground, and pleased with the soil", "fishing": "It was this big", "birdwatching": "Gone to see what that was", "bell-ringing": "Stand", "darts": "Finished on a double", "painting": "Signed, in the corner", "knitting": "Cast off",
         "baking": "Done, when it sounds hollow", "model trains": "On time", "metal detecting": "Found", "poetry": "Didn’t need to rhyme", "cribbage": "And one for his nob"}
# What people say, by what the one who has gone was like. {first} is who they mean.
SAID = {"chatty": ["“It’s very quiet. I keep leaving gaps for {first} to talk in.”", "“{first} once told me a story that took from here to the shop, and back, and we hadn’t gone in.”"],
        "nosy": ["“I still draw the curtains when I’ve got news. {first} would’ve seen.”", "“{first} knew everybody’s business, and sent everybody a card about it.”"],
        "kind": ["“I’ve still got a pie dish of {first}’s. I don’t think I was ever meant to give it back.”", "“When I had the flu, {first} came round every day, and never once said that I looked awful.”"],
        "grumpy": ["“{first} complained about me for years. I’d give anything for ten minutes of it.”", "“{first} said that I was the least annoying person in the village. I’ve had it framed.”"],
        "shy": ["“{first} didn’t say much. I could tell you all of it, word for word.”", "“We sat on the bench every Tuesday, {first} and me, and never said a thing. It was lovely.”"],
        "proud": ["“{first} showed me that cup once a week. I’d like to see it again.”", "“{first} told everybody that the village would be nothing without {first}. It’s a bit true.”"],
        "dreamy": ["“{first} was always looking at something. I’ve started stopping to see what.”", "“{first} was late for everything, and always had a good reason, and it was always a cloud.”"],
        "tidy": ["“I folded the tea towels properly this morning. That was for {first}.”", "“{first} once swept my path, because it was on the way.”"],
        "daring": ["“{first} went across the pond on a door. I held the coats.”", "“I’d never have jumped in if {first} hadn’t gone first.”"],
        "honest": ["“{first} told me that the hat was a mistake. It was. Nobody else said.”", "“If {first} said that a thing was good, you could put your house on it.”"],
        "early": ["“There’s no light on across the way at five now. I hadn’t known that I looked for it.”", "“{first} had always done a day’s work by the time I got up, and never mentioned it. Well, once.”"],
        "nightowl": ["“I couldn’t sleep, and I looked out, and there wasn’t a light on. That’s when it hit me.”", "“If you couldn’t sleep, you could always knock at {first}’s. The kettle was on.”"]}
MARRIED = ["“I still put two cups out. I don’t mind. I drink them both.”", "“I’ve moved over to the middle of the bed. I keep moving back.”"]
CHILD = ["“I’ve started saying the things that {first} used to say. I said I never would.”", "“I rang the number the other day, to ask how long you do an egg for.”"]
PARENT = ["“I’ve kept the drawings. All of them. Even the ones that were on the wall.”"]


def _book(village):
    return village.resting or {}


def _note(village, who):
    return dict(dict(said=[], words="", flowers=[], yours=-99), **_book(village).get(who, {}))


def gone(village):
    """Everybody who has died here, the latest first."""
    return sorted((p for p in village.people.values() if not p.alive and not p.moved and not p.guest and p.left), key=lambda p: (-p.left, int(p.id[1:])))


def _speaks(village, dice, q, p, memory="", married=False):
    """What one person has to say about another."""
    if memory and not married and dice.random() < .5:
        return f"{q.first} still talks about {memory}."
    lines = MARRIED if married else CHILD if p.id in q.parents else PARENT if q.id in p.parents else [line for way in p.traits for line in SAID[way]]
    return dice.choice(lines).format(first=p.first)


def remember(village, p):
    """Somebody is about to be forgotten by the machinery. Write down who won't forget them."""
    today, dice = village.today(), random.Random(f"resting {village.seed} {p.id}")
    fond = [q for q in village.living() if q is not p and not (q.you or q.guest or q.visiting) and q.age(today) > 6 and (q.relations.get(p.id, 0) >= FOND or q.id == p.partner)]
    fond.sort(key=lambda q: (q.id != p.partner, -q.relations.get(p.id, 0), int(q.id[1:])))
    said, used = [], set()
    for q in fond[:FEW]:
        good = [what for _, who, amount, what in q.memories if who == p.id and amount > 0]
        for _ in range(6):                               # try not to have two people say the same thing
            line = _speaks(village, dice, q, p, good[-1] if good else "", q.id == p.partner)
            if line not in used:
                break
        used.add(line)
        said.append(dict(who=q.id, name=q.name, text=line))
    village.resting = {**_book(village), p.id: dict(_note(village, p.id), said=said)}


def in_flower(village):
    month = village.today().month
    return [key for key, (_, months) in FLOWERS.items() if month in months]


def _fresh(village, note):
    return [f for f in note["flowers"] if village.minute - f["t"] < FRESH * DAY]


def visiting_them(village, person):
    """On a Sunday afternoon, whoever was fondest goes up to the churchyard with some flowers: where, doing what, and for how long."""
    now, day = village.minute % DAY, village.minute // DAY
    if not village.resting or village.today().weekday() != SUNDAY or not HOURS[0] <= now < HOURS[1] or person.you or person.guest or village.sky() in ("storm", "snow"):
        return None
    for who, note in _book(village).items():
        said = [one["who"] for one in note.get("said", []) if village.people[one["who"]].alive]
        # They take it in turns, and nobody goes twice in an afternoon.
        if not said or said[(day // 7) % len(said)] != person.id or who not in village.people or any(f["who"] == person.id and village.minute - f["t"] < DAY for f in note["flowers"]):
            continue
        note["flowers"] = _fresh(village, note)[-5:] + [dict(who=person.id, kind=random.Random(f"flowers {village.seed} {who} {day}").choice(in_flower(village)), t=village.minute)]
        return "churchyard", TAKING.format(first=village.people[who].first), 50
    return None


def _whose(village, who):
    p = next((p for p in gone(village) if p.id == who), None) if isinstance(who, str) else None
    if not village.you:
        raise ValueError("you’ll have to move in first")
    if not p:
        raise ValueError("there’s nobody of that name here")
    return p


def leave(village, who, kind):
    """Bring some flowers. You can do it once a day."""
    p, me = _whose(village, who), resident.you(village)
    if not isinstance(kind, str) or kind not in in_flower(village):
        raise ValueError("there aren’t any of those about")
    note, day = _note(village, p.id), village.minute // DAY
    if note["yours"] == day:
        raise ValueError(f"you’ve already been to see {p.first} today")
    first = note["yours"] < 0
    note.update(yours=day, flowers=_fresh(village, note)[-5:] + [dict(who=me.id, kind=kind, t=village.minute)])
    village.resting = {**_book(village), p.id: note}
    saw = next((village.people[one["who"]] for one in note["said"] if village.people[one["who"]].alive), None)
    if saw and first:
        village.recall(saw, me, 8, YOURS.format(me=me.first, flowers=FLOWERS[kind][0], p=p.first))
        return f"You’ve left {FLOWERS[kind][0]}. {saw.first} saw you from the gate, and didn’t say anything, and nodded."
    return f"You’ve left {FLOWERS[kind][0]}."


def choices(p):
    """What might go on the stone. The first is what's there already."""
    return [f"Remembered for {words.HOBBIES[p.hobby][1]}"] + [STONE[way] for way in p.traits] + [HOBBY[p.hobby]]


def inscribe(village, who, said):
    p = _whose(village, who)
    if not isinstance(said, str) or len(said) > LONGEST * 3:
        raise ValueError("that won’t fit")
    said = " ".join(said.split()).rstrip(".")
    if len(said) > LONGEST:
        raise ValueError("that won’t fit. The mason’s only got sixty letters")
    if not said:
        raise ValueError("it ought to say something")
    if not all(letter.isalnum() or letter in SPELLING for letter in said):
        raise ValueError("the mason can’t do one of those letters")
    village.resting = {**_book(village), p.id: dict(_note(village, p.id), words=said)}
    return "The mason’s been, and it looks very well."


def on_the_stone(village, p):
    return _note(village, p.id)["words"] or choices(p)[0]


def page(village):
    """Everybody who has died since you've been looking, and the old stones as well."""
    yard, found, away = ghosts.churchyard(village), [], set(seaside.away(village)) | set(visiting.away(village))
    for p in gone(village):
        note, day = _note(village, p.id), village.date_of(p.left)
        said = note["said"]
        if not said:                                     # this was before anybody wrote it down, but there are still people who'll say something
            dice = random.Random(f"resting {village.seed} {p.id}")
            near = [q for q in village.living() if not (q.you or q.guest or q.visiting) and q.age(village.today()) > 20 and q.age(day) > 6 and (p.id in q.parents or q.id in p.parents or int(q.id[1:]) < int(p.id[1:]) + 8)]
            near.sort(key=lambda q: (p.id not in q.parents, q.id not in p.parents, int(q.id[1:])))
            said = [dict(who=q.id, name=q.name, text=_speaks(village, dice, q, p)) for q in near[:1]]
        found.append(dict(id=p.id, name=p.name, first=p.first, born=p.born[:4], died=f"{day.day} {day:%B} {day.year}", age=p.age(day), coat=p.coat, hat=p.hat, height=p.height, words=on_the_stone(village, p), choices=choices(p),
                          said=[dict(one, here=village.people[one["who"]].alive and one["who"] not in away) for one in said], been=note["yours"] == village.minute // DAY,
                          flowers=[dict(kind=f["kind"], name=village.people[f["who"]].name, you=f["who"] == (village.you or {}).get("id"), days=(village.minute - f["t"]) // DAY) for f in _fresh(village, note)]))
    ours = {one["id"] for one in found}
    return dict(yard, stones=[s for s in yard["stones"] if s["up"] or s["id"] not in ours], ours=found, flowers=[dict(key=key, name=FLOWERS[key][0]) for key in in_flower(village)], you=bool(village.you), longest=LONGEST)
