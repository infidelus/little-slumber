"""
The churchyard, and what gets up out of it on Hallowe'en.

Every headstone can be read. On the last night of October a few of the people
underneath turn out to have left something unfinished, and each of them needs
one particular sort of villager to put it right. Find them the right person and
they will rest. Otherwise they will be back next year.
"""
import random

from . import words

# Copied before anybody adds names of their own, so that old headstones never change.
WOMEN, MEN, FAMILIES = tuple(words.FEMALE), tuple(words.MALE), tuple(words.SURNAMES)
DAY = 1440
RISE, FADE = 20 * 60, 5 * 60          # from eight in the evening until five in the morning
A_NIGHT = 3                           # how many get up in any one year
TRIES = 3


def tonight(village):
    """The year of the haunting that is going on at this moment, or None."""
    today, now = village.today(), village.minute % DAY
    if (today.month, today.day) == (10, 31) and now >= RISE or (today.month, today.day) == (11, 1) and now < FADE:
        return today.year
    return None


def headstones(village):
    """The six old stones, which depend only on the village's number, and then anybody who has died since."""
    rng, stones = random.Random(f"churchyard {village.seed}"), []
    causes, wants = rng.sample(words.EPITAPHS, 6), rng.sample(list(words.WANTS), 6)
    for i in range(6):
        she = rng.random() < 0.5
        first = rng.choice(WOMEN if she else MEN)
        born = rng.randint(1690, 1850)
        stones.append(dict(id=f"stone{i}", name=f"{first} {rng.choice(FAMILIES)}", years=f"{born} to {born + rng.randint(31, 88)}",
                           epitaph=causes[i], want=wants[i]))
    for p in village.people.values():
        if not p.alive and not p.moved and not p.guest:
            years = f"{p.born[:4]} to {village.date_of(p.left).year}" if p.left else f"born {p.born[:4]}"
            stones.append(dict(id=p.id, name=p.name, years=years, want=p.hobby,
                               epitaph=(village.resting or {}).get(p.id, {}).get("words") or f"Remembered for {words.HOBBIES[p.hobby][1]}"))
    return stones


def suits(village, person, want):
    """Is this the sort of person the ghost is after?"""
    if want == "oldest":
        return person.born == min(p.born for p in village.living() if not p.guest)
    return want == person.hobby or want in person.traits


def _candidates(village, want):
    return [p for p in village.living() if not p.guest and suits(village, p, want)]


def watch(village):
    """Called every three minutes."""
    year = tonight(village)
    if not year:
        return
    if not village.haunting or village.haunting["year"] != year:
        _get_up(village, year)
    places, shaken = list(village.map.places.values()), {g["seen"] for g in village.haunting["ghosts"]}
    for ghost in village.haunting["ghosts"]:
        if ghost["state"] != "about":
            continue
        # Straight through hedges, walls and the pond. They have stopped minding.
        for axis in (0, 1):
            ghost["at"][axis] += max(-1, min(1, ghost["to"][axis] - ghost["at"][axis]))
        if ghost["at"] == ghost["to"]:
            place = village.rng.choice(places)
            ghost["to"] = [place["x"], place["y"] + 1]
        if not ghost["seen"] and village.rng.random() < 0.2:
            for p in village.living():
                if p.id in shaken:
                    continue                     # once is enough for anybody
                outside = not p.place or village.map.places[p.place].get("outdoors")
                if outside and max(abs(p.x - ghost["at"][0]), abs(p.y - ghost["at"][1])) <= 4:
                    ghost["seen"] = p.id
                    shaken.add(p.id)
                    p.mood -= 4
                    village.tell(f"{p.name} {village.rng.choice(words.HAUNTED)}", "ghost", 6, [p])
                    break


def _get_up(village, year):
    rng, yard = village.rng, village.map.places["churchyard"]
    restless = [s for s in headstones(village) if s["id"] not in village.at_rest and _candidates(village, s["want"])]
    chosen = rng.sample(restless, min(A_NIGHT, len(restless)))
    village.haunting = dict(year=year, ghosts=[
        dict(id=s["id"], want=s["want"], tries=TRIES, state="about", seen="",
             at=[yard["x"] + i, yard["y"]], to=[yard["x"] + i, yard["y"] + 2]) for i, s in enumerate(chosen)])
    if chosen:
        village.tell("Something has got up in the churchyard, and it is not the vicar.", "ghost", 7)
    else:
        village.tell("Nothing stirred in the churchyard. Everybody there has settled down nicely.", "ghost", 6)


def about(village):
    """For the map: who is abroad tonight, and where."""
    if not tonight(village) or not village.haunting:
        return []
    names = {s["id"]: s["name"] for s in headstones(village)}
    return [[g["id"], names[g["id"]], *g["at"]] for g in village.haunting["ghosts"] if g["state"] == "about"]


def churchyard(village):
    """Everything there is to read, and for anybody who is up, what they want."""
    abroad = {g["id"]: g for g in village.haunting["ghosts"]} if tonight(village) and village.haunting else {}
    stones = []
    for s in headstones(village):
        ghost, rest = abroad.get(s["id"]), village.at_rest.get(s["id"])
        stone = dict(id=s["id"], name=s["name"], years=s["years"], epitaph=s["epitaph"], up=False)
        if rest:
            stone["rest"] = f"At rest since Hallowe'en {rest['year']}, with thanks to {village.people[rest['who']].name}."
        elif ghost:
            stone.update(up=ghost["state"] == "about", tries=ghost["tries"], says=words.WANTS[s["want"]][0])
        stones.append(stone)
    return dict(tonight=bool(tonight(village)), stones=stones)


def bring(village, stone, person):
    """You have found somebody for this ghost. Are they the right one?"""
    ghost = next((g for g in village.haunting["ghosts"] if g["id"] == stone), None) if tonight(village) and village.haunting else None
    if not ghost or ghost["state"] != "about" or not person.alive or person.guest:
        raise ValueError("nobody there")
    name = next(s["name"] for s in headstones(village) if s["id"] == stone)
    if suits(village, person, ghost["want"]):
        ghost["state"] = "at rest"
        village.at_rest[stone] = dict(year=village.haunting["year"], who=person.id)
        person.mood += 15
        text = f"{person.name} met {name} in the churchyard, and {words.WANTS[ghost['want']][1]}. {name.split()[0]} has gone to rest."
        village.tell(text, "ghost", 8, [person])
        village.annals.append(dict(t=village.minute, kind="ghost", text=text))
        return dict(right=True, text=text)
    ghost["tries"] -= 1
    person.mood -= 5
    if not ghost["tries"]:
        ghost["state"] = "sulking"
        text = f"\u201cNever mind,\u201d said {name}. \u201cI've waited this long.\u201d And went back to bed until next year."
        village.tell(f"{name} got tired of being introduced to the wrong people, and went back to bed.", "ghost", 6)
        return dict(right=False, text=text)
    return dict(right=False, text=village.rng.choice(words.WRONG_PERSON).format(name=person.first))
