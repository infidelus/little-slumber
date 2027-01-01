"""
The jar in the church porch, where people leave slips of paper about things they
would like and are too shy, or too proud, to ask for.

Nobody signs them. There is generally something on the slip that gives them away, and
more is noticed as the days go by. When you have worked out who it is, you can see to it
quietly, and what you do is real: a new hat is worn, and a mended feud stays mended.

It uses dice of its own, and nothing here happens by itself except the writing of slips,
so that nothing else depends on it.
"""
import random
from datetime import timedelta

from . import council, words

DAY = 1440
SLIPS = 3                      # in the jar at once
KEPT = 14                      # days before somebody thinks better of it, and takes theirs back


def _feud(village, person):
    """Somebody they have fallen out with, if there is anybody."""
    for key, bond in village.bonds.items():
        pair = key.split("|")
        if bond["kind"] == "feud" and person.id in pair:
            other = village.people[pair[0] if pair[1] == person.id else pair[1]]
            if other.alive and not other.you and not other.visiting:
                return other
    return None


def _friendless(village, person):
    return not any(bond["kind"] == "friends" and person.id in key.split("|") for key, bond in village.bonds.items())


def _birthday_soon(village, person):
    today = village.today()
    return any((today + timedelta(days=n)).isoformat()[5:] == person.born[5:] for n in range(2, 12))


def _possible(village, person, dice):
    """Everything that this person might hope for, as (kind, somebody else, something)."""
    found, today, adult = [], village.today(), village.is_adult(person)
    feud = _feud(village, person)
    if feud:
        found.append(("sorry", feud.id, ""))
    if _friendless(village, person):
        near = [q for q in village.living() if not village.related(person, q) and village.is_adult(q) == adult and q.age(today) >= 8 and not (q.you or q.guest or q.visiting)
                and "|".join(sorted((person.id, q.id))) not in village.bonds and person.relations.get(q.id, 0) > -5]
        if near:
            found.append(("friend", max(near, key=lambda q: (person.relations.get(q.id, 0), q.id)).id, ""))
    if adult and not any(q.dog for q in village.living() if q.home == person.home):
        taken = [q.dog for q in village.living() if q.dog]
        free = [name for name in words.DOGS if name not in taken]
        if free:
            found.append(("dog", "", dice.choice(free)))
    if _birthday_soon(village, person):
        found.append(("birthday", "", ""))
    found.append(("hobby", "", dice.choice([h for h in words.HOBBIES if h != person.hobby])))
    found.append(("hat", "", dice.choice([h for h in words.HATS if h not in (person.hat, "no hat at all")])))
    found.append(("coat", "", dice.choice([c for c in words.COATS if c != person.coat])))
    found.append(("noticed", "", ""))
    return found


def _still(village, slip):
    """Whether it still makes sense. Feuds end, people leave, and dogs arrive."""
    person, other = village.people[slip["who"]], village.people.get(slip["other"])
    if not person.alive or person.visiting or person.you or slip["other"] and not other.alive:
        return False
    if slip["kind"] == "sorry":
        return "|".join(sorted((person.id, other.id))) in village.bonds and _feud(village, person) is not None
    if slip["kind"] == "friend":
        return _friendless(village, person)
    if slip["kind"] == "dog":
        return not person.dog
    if slip["kind"] == "hobby":
        return person.hobby != slip["thing"]
    return True


def _write(village, jar, day):
    """Somebody comes by when nobody is looking."""
    jar["number"] += 1
    dice = random.Random(f"slip {village.seed} {jar['number']}")
    busy, lately = [s["who"] for s in jar["slips"]], [g["who"] for g in jar["granted"][-12:]]
    able = [p for p in village.living() if p.age(village.today()) >= 8 and not (p.you or p.guest or p.visiting) and p.id not in busy and p.id not in lately]
    if not able:
        return
    kinds = [s["kind"] for s in jar["slips"]] + jar["last"][-3:]
    person = dice.choice(able)
    hopes = [h for h in _possible(village, person, dice) if h[0] not in kinds] or _possible(village, person, dice)
    kind, other, thing = hopes[0] if hopes[0][0] in ("sorry", "birthday") else dice.choice(hopes)
    jar["last"] = (jar["last"] + [kind])[-4:]
    jar["slips"].append(dict(n=jar["number"], kind=kind, who=person.id, other=other, thing=thing, line=dice.randrange(len(words.HOPES[kind]["slips"])), since=day, asked=-1, wrong=[], found=False))


def watch(village):
    """Once a day, first thing, somebody looks in the jar."""
    day = village.minute // DAY
    if village.hopes is None:
        village.hopes = dict(day=-1, number=0, slips=[], granted=[], last=[], many=0)
    jar = village.hopes
    if jar["day"] == day or village.minute % DAY < 7 * 60 and jar["day"] >= 0:
        return
    first, jar["day"] = jar["day"] < 0, day
    jar["slips"] = [s for s in jar["slips"] if _still(village, s) and (s["found"] or day - s["since"] < KEPT)]
    for _ in range(SLIPS if first else 1):
        if len(jar["slips"]) < SLIPS:
            _write(village, jar, day)


def _noticed(village, slip):
    """How much anybody's spotted so far. There's something new every other day, up to three."""
    return min(3, 1 + (village.minute // DAY - slip["since"]) // 2)


def _marks(village, slip):
    """The same as the clues, but for whoever's drawing it: what fell on it, whose sort of writing it is, and the wool."""
    person, many = village.people[slip["who"]], _noticed(village, slip)
    return dict(crumb=person.hobby, hand=person.traits[slip["n"] % len(person.traits)] if many > 1 else "", wool=person.coat if many > 2 and slip["kind"] != "coat" else "")


def _known(village, person):
    """What everybody knows about them. None of it's a secret, or you could find it on the page about them."""
    born = village.today().replace(month=int(person.born[5:7]), day=min(28, int(person.born[8:10])))
    return dict(id=person.id, name=person.name, first=person.first, hobby=person.hobby, coat=person.coat, traits=[council.KINDS[t] for t in person.traits], born=f"{int(person.born[8:10])} {born:%B}",
                height=person.height, dog=person.dog or "")


def _clues(village, slip):
    """What can be seen on the slip, and more of it every other day."""
    person = village.people[slip["who"]]
    seen = [f"There is {words.HOBBIES[person.hobby][2]} on it.", words.HAND[person.traits[slip["n"] % len(person.traits)]], f"A thread of {person.coat} wool has caught on the lid."]
    if slip["kind"] == "coat":
        seen[2] = "It was " + ("pushed in by somebody who had to reach up." if person.height == "short" else "put in without anybody needing the step.")
    return seen[:_noticed(village, slip)]


def _slip(village, n):
    watch(village)
    slip = next((s for s in village.hopes["slips"] if s["n"] == n and type(n) is int), None)
    if not slip or not _still(village, slip):
        raise ValueError("that one is not in the jar any more")
    return slip


def guess(village, n, who):
    """Ask somebody, in a roundabout way, whether it was them. You can only do it once a day for each slip."""
    slip, day = _slip(village, n), village.minute // DAY
    if type(who) is not str or who not in village.people or not village.people[who].alive or village.people[who].you:
        raise ValueError("there is nobody of that name to ask")
    if slip["found"]:
        raise ValueError("you know who that one is")
    if slip["asked"] == day:
        raise ValueError("you have asked somebody about that one today, and people will talk")
    slip["asked"], person = day, village.people[who]
    if who == slip["who"]:
        slip["found"] = True
        return dict(right=True, said=random.Random(f"yes {village.seed} {n}").choice(words.HOPE_YES).format(a=person.first))
    slip["wrong"].append(who)
    return dict(right=False, said=random.Random(f"no {village.seed} {n} {day}").choice(words.HOPE_NO).format(a=person.first))


def grant(village, n):
    """See to it, and say nothing."""
    slip = _slip(village, n)
    if not slip["found"]:
        raise ValueError("you do not know whose it is yet")
    person, other, thing, kind = village.people[slip["who"]], village.people.get(slip["other"]), slip["thing"], slip["kind"]
    person.mood += 18
    if kind in ("sorry", "friend"):
        key = "|".join(sorted((person.id, other.id)))
        if kind == "sorry":
            village.bonds.pop(key, None)
        for one, two in ((person, other), (other, person)):
            one.relations[two.id] = max(one.relations.get(two.id, 0), 10 if kind == "sorry" else 45)
    elif kind == "dog":
        person.dog = thing
    elif kind == "hobby":
        person.hobby = thing
    elif kind == "hat":
        person.hat = thing
    elif kind == "coat":
        person.coat = thing
    said = _fill(village, slip, words.HOPES[kind]["after"])
    village.tell(said, "village", 5, [person] + ([other] if other else []))
    jar = village.hopes
    jar["slips"].remove(slip)
    jar["granted"] = (jar["granted"] + [dict(who=person.id, text=_fill(village, slip, words.HOPES[kind]["slips"][slip["line"]]), after=said, day=village.minute // DAY)])[-30:]
    jar["many"] += 1
    return dict(said=said)


def _fill(village, slip, text):
    person, other = village.people[slip["who"]], village.people.get(slip["other"])
    return text.format(a=person.name, first=person.first, b=other.name if other else "", other=other.first if other else "", thing=slip["thing"], them=person.them, their=person.their, hobby=person.hobby)


def page(village):
    watch(village)
    jar, day, people = village.hopes, village.minute // DAY, village.people
    slips = []
    for s in jar["slips"]:
        if _still(village, s):
            slips.append(dict(n=s["n"], text=_fill(village, s, words.HOPES[s["kind"]]["slips"][s["line"]]), clues=_clues(village, s), marks=_marks(village, s), more=day - s["since"] < 4, asked=s["asked"] == day, found=s["found"],
                              wrong=[people[w].first for w in s["wrong"]], ruled=s["wrong"], who=dict(id=s["who"], name=people[s["who"]].name) if s["found"] else None,
                              favour=_fill(village, s, words.HOPES[s["kind"]]["favour"]) if s["found"] else ""))
    able = sorted((p for p in village.living() if p.age(village.today()) >= 8 and not (p.you or p.guest or p.visiting)), key=lambda p: (p.first, p.id))
    return dict(slips=slips, many=jar["many"], people=[_known(village, p) for p in able],
                granted=[dict(id=g["who"], name=people[g["who"]].name, text=g["text"], after=g["after"]) for g in jar["granted"][::-1][:12]])
