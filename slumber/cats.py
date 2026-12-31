"""
The cats, and how many dinners each of them is really getting.

Every cat has a home. It also has a round. If it turns up near a cottage when
somebody is in, it may be fed, and a household that has fed a cat often enough
gives it a name and starts to think of it as theirs. Sooner or later two of the
households compare notes.
"""
from . import beast, catwatch, labels, words

DAY = 1440
OURS_NOW = 6                   # this many meals, and they have given it a name
LATELY = 3 * DAY               # as far back as anybody can remember where it was
NEAR = 4                       # how many squares from a door counts as asking


def tidy(cat):
    """Cats from older villages have not been written down in this much detail."""
    cat.setdefault("meals", {})
    cat.setdefault("aliases", {})
    cat.setdefault("round", [])
    cat.setdefault("known", False)
    return cat


def _indoors(village):
    """Who is in and awake, cottage by cottage."""
    found = {}
    for p in village.living():
        if p.place == p.home and p.activity != "asleep" and not p.guest:
            found.setdefault(p.home, []).append(p)
    return found


def prowl(village):
    """Every twenty minutes: move about a bit, and see what is for dinner."""
    night, rng, indoors = village.is_dark(), village.rng, _indoors(village)
    for cat in village.cats:
        tidy(cat)
        home = village.map.places[cat["home"]]["door"]
        for _ in range(rng.randint(0, 4 if night else 2)):
            dx, dy = rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
            x, y = cat["x"] + dx, cat["y"] + dy
            if village.map.get(x, y) in tuple("#,.g^aT=") and abs(x - home[0]) + abs(y - home[1]) < 11:
                cat["x"], cat["y"] = x, y
        for place, people in indoors.items():
            door = village.map.places[place]["door"]
            if abs(cat["x"] - door[0]) + abs(cat["y"] - door[1]) <= NEAR and rng.random() < 0.6:
                _feed(village, cat, place, people)
                break


def _feed(village, cat, place, people):
    if any(visit[1] == place and village.minute - visit[0] < 300 for visit in cat["round"]):
        return                                   # even a cat has to leave a decent interval
    cook = village.rng.choice(people)
    dish = village.rng.choice(words.CAT_DINNERS)
    cat["round"].append([village.minute, place, cook.id, dish])
    del cat["round"][:-14]
    cat["meals"][place] = cat["meals"].get(place, 0) + 1
    labels.fed(village, cat, place, cook, dish)
    if place != cat["home"] and place not in cat["aliases"] and cat["meals"][place] >= OURS_NOW:
        taken = set(cat["aliases"].values()) | {c["name"] for c in village.cats}
        cat["aliases"][place] = village.rng.choice([n for n in words.CAT_ALIASES if n not in taken] or words.CAT_ALIASES)


def new_day(village):
    """Now and then the truth comes out, or a cat makes other arrangements."""
    rng, lived_in = village.rng, {}
    for p in village.living():
        if village.is_adult(p) and not p.guest:
            lived_in.setdefault(p.home, []).append(p)
    for cat in village.cats:
        tidy(cat)
        for place in [p for p in cat["aliases"] if p not in lived_in]:
            del cat["aliases"][place]
        if cat["home"] not in lived_in:
            choices = [p for p in cat["meals"] if p in lived_in]
            if choices:
                new = max(choices, key=lambda p: (cat["meals"][p], p))
                cat["home"] = new
                cat["aliases"].pop(new, None)
                village.tell(f"{cat['name']} the cat has moved in with {rng.choice(lived_in[new]).name}, bringing nothing.", "cat", 4)
        believers = [cat["home"], *cat["aliases"]]
        if not cat["known"] and len(believers) >= 3 and cat["home"] in lived_in and rng.random() < 1 / 25:
            found_out(village, cat, [rng.choice(lived_in[place]) for place in believers])


def found_out(village, cat, people):
    """Several people discover that they have the same cat."""
    cat["known"] = True
    names = [cat["name"], *cat["aliases"].values()]
    owner, first, *_ = people
    told = ", ".join(f"\u201c{name}\u201d at {village.place_name(p.home)}" for name, p in zip(names[1:], people[1:]))
    dinners = sum(cat["meals"].get(p.home, 0) for p in people)
    village.tell(f"It has come out that {cat['name']}, of {village.place_name(cat['home'])}, is also {told}, and has had {dinners} dinners on the strength of it. "
                 f"{village.rng.choice(words.CAT_COMMENTS)}", "cat", 8, [owner, first])
    for person in people[1:]:
        if set(person.traits) & {"proud", "grumpy"}:
            village.recall(owner, person, -7, f"{person.first} claimed that {cat['name']} was {person.their} cat")
            village.recall(person, owner, -7, f"{owner.first} said that {cat['name']} was never {person.first}\u2019s cat")
        else:
            village.recall(owner, person, 9, f"{owner.first} and {person.first} found they had been sharing a cat")
            village.recall(person, owner, 9, f"{owner.first} and {person.first} found they had been sharing a cat")


def _day(village, minute):
    ago = village.minute // DAY - minute // DAY
    return ("today", "yesterday")[ago] if ago < 2 else f"on {village.date_of(minute):%A}"


def board(village):
    """For the browser: every cat, and everybody it has taken in."""
    found, marks = [], beast.marks(village)
    for number, cat in enumerate(village.cats):
        tidy(cat)
        homes = [dict(place=village.place_name(place), name=name, meals=cat["meals"].get(place, 0), official=place == cat["home"])
                 for place, name in [(cat["home"], cat["name"]), *sorted(cat["aliases"].items(), key=lambda a: -cat["meals"].get(a[0], 0))]]
        recent = [r for r in cat["round"] if village.minute - r[0] < DAY]
        lately = [r for r in cat["round"] if village.minute - r[0] < LATELY]
        found.append(dict(doing=catwatch.doing(village, number), at=[cat["x"], cat["y"]], start=village.map.places[cat["home"]]["door"], label=labels.page(village, cat), number=number, name=cat["name"], colour=cat["colour"], marks=marks[number], text=beast.describe(marks[number]), homes=homes, known=cat["known"], dinners=len(recent),
                          build=words.CAT_BUILDS[min(len(recent), len(words.CAT_BUILDS) - 1)],
                          round=[dict(at=village.clock(t), day=_day(village, t), dish=dish, place=village.place_name(place), door=village.map.places[place]["door"],
                                      by=dict(id=who, name=village.people[who].name)) for t, place, who, dish in lately[::-1]]))
    return found
