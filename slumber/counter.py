"""
Minding the shop: ten minutes behind the counter, while the shopkeeper sees to something.

Six people come in, one at a time. None of them asks for anything by name. You have two
tries at each, and the second time they explain it differently, which may be a help.

What is wanted stays on this side of things until you have handed something over. It
uses dice of its own, so that nothing else depends on it.
"""
import random

from . import words

DAY = 1440
OPEN, SHUT = 9 * 60, 17 * 60
QUEUE = 6
MOST = QUEUE * 2
ROOM = 24                      # how many different things fit on the shelves at once


def _why_not(village):
    now, today = village.minute % DAY, village.today()
    if today.weekday() == 6 or (today.month, today.day) in ((12, 25), (12, 26), (1, 1)):
        return "the shop is shut today"
    if not OPEN <= now < SHUT:
        return "the shop is shut. It opens at nine"
    return ""


def _keeper(village):
    return next((p for p in village.living() if p.job == "shopkeeper"), None)


def current(village):
    """Today's queue. It waits for you if you wander off, because this is England."""
    day, old = village.minute // DAY, village.counter
    if _why_not(village):
        return old if old and old["day"] == day else None
    if not old or old["day"] != day:
        dice, before = random.Random(f"counter {village.seed} {day}"), ((old or {}).get("before", []) + (old or {}).get("wanted", []))[-3 * QUEUE:]
        able = [p for p in village.living() if p.age(village.today()) >= 6 and not p.you and not p.guest and p.job != "shopkeeper"]
        people = dice.sample(able, min(QUEUE, len(able)))
        items = dice.sample([i for i in words.SHELVES if i not in before], len(people))
        village.counter = dict(day=day, wanted=items, before=before, best=(old or {}).get("best", 0), days=(old or {}).get("days", 0), told=(old or {}).get("told", -99), at=0, score=0,
                               queue=[dict(id=p.id, clues=dice.sample(range(len(words.SHELVES[item])), 2), tries=0, got="") for p, item in zip(people, items)])
    return village.counter


def stock(village, shop):
    """What is on the shelves today: everything that will be asked for, and enough other things to hide it."""
    dice = random.Random(f"stock {village.seed} {shop['day']}")
    others = [i for i in words.SHELVES if i not in shop["wanted"]]
    out = set(shop["wanted"] + dice.sample(others, ROOM - len(shop["wanted"])))
    return [i for i in words.SHELVES if i in out]


def _opening(village, person, day):
    """How they begin, which depends on who they are."""
    trait = next((t for t in person.traits if t in words.COUNTER_OPENINGS), "")
    dice = random.Random(f"opening {village.seed} {day} {person.id}")
    return dice.choice(words.COUNTER_OPENINGS[trait] if trait else words.COUNTER_PLAIN)


def serve(village, item):
    """Hand something over to whoever is at the front."""
    why = _why_not(village)
    if why:
        raise ValueError(why)
    shop = current(village)
    if type(item) is not str or item not in stock(village, shop):
        raise ValueError("there is none of that on the shelves")
    if shop["at"] >= len(shop["queue"]):
        raise ValueError("there is nobody left to serve")
    customer, wanted = shop["queue"][shop["at"]], shop["wanted"][shop["at"]]
    person, dice = village.people[customer["id"]], random.Random(f"served {village.seed} {shop['day']} {shop['at']} {customer['tries']}")
    customer["tries"] += 1
    right = item == wanted
    if right:
        points = 3 - customer["tries"]
        shop["score"] += points
        said = dice.choice(words.COUNTER_RIGHT[points])
        if village.you and points == 2 and person.alive:
            village.adjust(person, village.people[village.you["id"]], 3)
    elif customer["tries"] < 2:
        said = dice.choice(words.COUNTER_WRONG).format(item=item)
    else:
        said = dice.choice(words.COUNTER_GONE).format(wanted=wanted)
    said = said[0].upper() + said[1:]
    done = right or customer["tries"] >= 2
    if done:
        customer["got"] = item if right else "nothing"
        shop["at"] += 1
    finished = shop["at"] >= len(shop["queue"])
    if finished and done:
        shop["days"] += 1
        shop["best"] = max(shop["best"], shop["score"])
        if shop["score"] == 2 * len(shop["queue"]) and shop["day"] - shop["told"] >= 7:
            shop["told"] = shop["day"]
            village.tell(dice.choice(words.COUNTER_NEWS), "village", 4)
    return dict(right=right, done=done, said=said, by=person.name, wanted=wanted if done else "")


def page(village):
    shop, why = current(village), _why_not(village)
    keeper = _keeper(village)
    found = dict(why=why, shelves=stock(village, shop) if shop else [], keeper=dict(id=keeper.id, name=keeper.name, first=keeper.first) if keeper else None,
                 best=(village.counter or {}).get("best", 0), most=MOST, score=0, at=0, queue=[], customer=None, verdict="")
    if not shop:
        return found
    found.update(score=shop["score"], at=shop["at"], most=2 * len(shop["queue"]),
                 queue=[dict(id=c["id"], name=village.people[c["id"]].name, tries=c["tries"], got=c["got"]) for c in shop["queue"]])
    if shop["at"] < len(shop["queue"]):
        customer, wanted = shop["queue"][shop["at"]], shop["wanted"][shop["at"]]
        person = village.people[customer["id"]]
        found["customer"] = dict(id=person.id, name=person.name, first=person.first, opening=_opening(village, person, shop["day"]) if not customer["tries"] else "",
                                 clue=words.SHELVES[wanted][customer["clues"][min(1, customer["tries"])]], again=customer["tries"] > 0)
    else:
        share = shop["score"] / max(1, 2 * len(shop["queue"]))
        found["verdict"] = words.COUNTER_VERDICTS[0 if share >= 1 else 1 if share >= 0.75 else 2 if share >= 0.4 else 3]
    return found
