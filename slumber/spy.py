"""The I-Spy book.

There is a page for every week, with six things on it that can be seen from where you are sitting, if you wait. You
find one on the map, and click on it. Every one of them is about this village: the coats are coats that somebody has,
and the cottages have the people in them that it says they have.

The browser says what was clicked on. Whether it counts is decided here, by looking to see.
It uses dice of its own, so that nothing else depends on it.
"""

import random

from . import resident, traffic

DAY = 1440
STAR = 3                       # full pages, for a star
MOST_PAST = 12

# What it says, and who would do.
PLACES = {"pond": "Somebody at the duck pond", "green": "Somebody on the green", "bridge": "Somebody on the bridge", "churchyard": "Somebody in the churchyard", "allotments": "Somebody at the allotments",
          "wood": "Somebody up to something in the wood"}
RIDDLES = {"church": "Somewhere with a bell, and a rope that is yours if you want it", "pub": "Somewhere that is louder on a Friday", "shop": "Somewhere that sells string", "bakery": "Somewhere that has been up since four in the morning",
           "school": "Somewhere that you mustn’t run", "hall": "Somewhere with eighty chairs, all of them stacked", "surgery": "Somewhere with old magazines, and a small chair", "farm": "Somewhere that is up to its ankles"}
WILD = {"wings": ("Something wild, with wings", ("robin", "swallow", "heron", "kingfisher", "owl", "geese", "butterfly", "bat"), 10), "legs": ("Something wild, with four legs", ("squirrel", "rabbit", "deer", "fox", "hedgehog", "badger", "hare"), 15)}
POINTS = {"wearing": 10, "at": 5, "child": 5, "old": 10, "dog": 15, "riddle": 5, "home": 15, "cat": 10, "wheels": 20}

YES = ["That’s one. Put a tick, and don’t press too hard.", "Well spied.", "That counts. Somebody has seen you looking.", "Yes! Try not to point.", "Got it. You can put your hand down."]
NEWS = "{you} has filled in a whole page of the I-Spy book, and has sent off for a feather."


def _week(village):
    return (village.today().toordinal() - 1) // 7               # they start on a Monday


def _out(village, p):
    return p.alive and (not p.place or p.place in village.map.places and village.map.places[p.place]["outdoors"])


def _new_page(village, week):
    """Six things. Two coats, somebody somewhere, somebody of some sort, a place, and something that isn't a person."""
    dice, today = random.Random(f"spy {village.seed} {week}"), village.today()
    people = sorted((p for p in village.living() if not (p.guest or p.visiting or p.you)), key=lambda p: p.id)
    coats = sorted({(p.coat, p.hat) for p in people})
    found = [dict(kind="wearing", coat=coat, hat=hat) for coat, hat in dice.sample(coats, min(2, len(coats)))]
    found.append(dict(kind="at", place=dice.choice(sorted(PLACES))))
    sorts = [kind for kind, there in (("child", any(p.age(today) < 13 for p in people)), ("old", any(p.age(today) >= 70 for p in people)), ("dog", any(p.dog for p in people))) if there]
    if sorts:
        found.append(dict(kind=dice.choice(sorts)))
    homes = [p for p in people if p.home in village.map.places and village.is_adult(p)]
    if homes and dice.random() < .5:
        p = dice.choice(homes)
        found.append(dict(kind="home", place=p.home, who=p.name))
    else:
        found.append(dict(kind="riddle", place=dice.choice(sorted(RIDDLES))))
    found.append(dict(kind=dice.choice(["wings", "legs", "wheels"] + (["cat"] if village.cats else []))))
    dice.shuffle(found)
    return [dict(one, got="") for one in found]


def watch(village):
    """A new page every week."""
    week, book = _week(village), village.spying
    if book and book["week"] == week:
        return
    village.spying = dict(week=week, page=_new_page(village, week), points=book["points"] if book else 0, spied=book["spied"] if book else 0, full=book["full"] if book else 0)


def _words(one):
    kind = one["kind"]
    if kind == "wearing":
        return f"Somebody in {'an' if one['coat'][0] in 'aeiou' else 'a'} {one['coat']} coat, with {one['hat']}"
    if kind == "at":
        return PLACES[one["place"]]
    if kind == "riddle":
        return RIDDLES[one["place"]]
    if kind == "home":
        return f"The front door of {one['who']}"
    if kind in WILD:
        return WILD[kind][0]
    return dict(child="Somebody under thirteen", old="Somebody over seventy", dog="A dog, taking somebody for a walk", cat="A cat, out on business", wheels="Something with wheels")[kind]


def _worth(one):
    return WILD[one["kind"]][2] if one["kind"] in WILD else POINTS[one["kind"]]


def _seen(village, what, which):
    """What is really there: a name for it, and something that says whether it will do."""
    today = village.today()
    if what == "person":
        p = village.people.get(which) if type(which) is str else None
        if not p or not _out(village, p):
            raise ValueError("they have gone in")
        tests = dict(wearing=lambda one: (p.coat, p.hat) == (one["coat"], one["hat"]), at=lambda one: p.place == one["place"], child=lambda one: p.age(today) < 13, old=lambda one: p.age(today) >= 70,
                     dog=lambda one: bool(p.dog) and p.activity.startswith("walking "))
        return p.first, f"That is {p.first}, in {'an' if p.coat[0] in 'aeiou' else 'a'} {p.coat} coat, with {p.hat}", tests
    if what == "place":
        place = village.map.places.get(which) if type(which) is str else None
        if not place or place["outdoors"]:
            raise ValueError("there is nothing there but grass")
        name = village.place_name(which)
        return name, f"That is {name}", dict(riddle=lambda one: one["place"] == which, home=lambda one: one["place"] == which)
    if what == "creature":
        kind = next((w["kind"] for w in village.wild if type(which) is int and w["id"] == which), None)
        if not kind:
            raise ValueError("it has gone. They do that")
        name = "some geese" if kind == "geese" else f"{'an' if kind[0] in 'aeiou' else 'a'} {kind}"
        return name, f"That is {name}", {sort: (lambda one, sort=sort: kind in WILD[sort][1]) for sort in WILD}
    if what == "cat" and village.cats:
        return "a cat", "That is a cat", dict(cat=lambda one: True)
    if what == "wheels":
        if not traffic.on_the_road(village):
            raise ValueError("it has gone round the corner")
        return "something with wheels", "That has got wheels on", dict(wheels=lambda one: True)
    raise ValueError("there is nothing there but grass")


def look(village, what, which):
    """Somebody has clicked on something."""
    if not village.spying:
        raise ValueError("the book hasn’t come yet")
    name, said, tests = _seen(village, what if type(what) is str else "", which)
    fits = [one for one in village.spying["page"] if one["kind"] in tests and tests[one["kind"]](one)]
    fresh = [one for one in fits if not one["got"]]
    if not fresh:
        raise ValueError(f"{said}. {'You have ticked that one off' if fits else 'It isn’t what you are looking for'}")
    book, one = village.spying, max(fresh, key=_worth)
    one["got"] = name
    book["points"] += _worth(one)
    book["spied"] += 1
    text = f"{said}. {YES[book['spied'] % len(YES)]}"
    if all(each["got"] for each in book["page"]):
        book["full"] += 1
        you = resident.you(village) if village.you else None
        village.tell(NEWS.format(you=you.name if you else "A visitor"), "village", 4, [you] if you else [])
        text = f"{said}. That is the whole page! You can send off for a feather."
    return text


def is_open(village):
    return bool(village.spying) and any(not one["got"] for one in village.spying["page"])


def page(village):
    book = village.spying
    if not book:
        return dict(page=[], points=0, spied=0, full=0, days=0, need=STAR)
    return dict(page=[dict(text=_words(one), kind=one["kind"], coat=one.get("coat", ""), hat=one.get("hat", ""), points=_worth(one), got=one["got"]) for one in book["page"]],
                points=book["points"], spied=book["spied"], full=book["full"], days=7 - (village.today().toordinal() - 1) % 7, need=STAR)
