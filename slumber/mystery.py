"""
The mysteries: once a week or so, something goes missing.

Nothing here is faked. The culprit really does get up in the night, walk across
the map and take the thing, and anybody who tells you where they were is reading
from a genuine record of their movements. Only the culprit lies.
"""
from . import resident, words
from .almanac import WET


def _tidings_reach_the_owner(village, case):
    """Whoever looks after the place takes a dim view of whoever robbed it."""
    culprit = village.people[case["culprit"]]
    for p in village.living():
        if p.job and p is not culprit and village.workplace(p) == case["place"]:
            village.recall(p, culprit, -20, f"{culprit.first} took {case['item']}")


def plan(village):
    """Choose a culprit and a target for tonight."""
    rng = village.rng
    adults = [p for p in village.living() if village.is_adult(p) and p.age(village.today()) < 80
              and p.job not in ("constable",) and not p.guest and not p.you]

    def looks(p):
        return p.hobby, p.coat, p.height

    # The three clues (hobby, coat, height) must point at exactly one adult.
    everyone = [looks(p) for p in village.living() if village.is_adult(p)]
    suspects = [p for p in adults if everyone.count(looks(p)) == 1]
    if not suspects:
        return
    culprit = rng.choice(suspects)
    used = [m["item"] for m in village.cases[-8:]]
    loot = [l for l in words.LOOT if l[0] not in used
            and not (culprit.job and village.workplace(culprit) == l[1])]
    if village.season() != "autumn":
        loot = [l for l in loot if "pumpkin" not in l[0]]
    item, place = rng.choice(loot)
    # Late, but on the same calendar day: between ten past eleven and twenty to midnight.
    village.heist = dict(culprit=culprit.id, item=item, place=place,
                         t=village.minute - village.minute % 1440 + rng.randint(23 * 60 + 10, 23 * 60 + 40),
                         stage="waiting", seen=[])


def watch(village):
    """Called every minute while a theft is under way, to notice who notices."""
    heist = village.heist
    culprit = village.people[heist["culprit"]]
    if not culprit.alive:
        village.heist = None
        return
    if heist["stage"] == "waiting":
        if village.minute >= heist["t"]:
            heist["stage"] = "going"
            culprit.until = 0
        return
    if not culprit.place:
        for p in village.living():
            if p is culprit or p.id in heist["seen"] or p.home == culprit.home or not village.is_adult(p):
                continue
            close = abs(p.x - culprit.x) + abs(p.y - culprit.y)
            if (not p.place and close < 9) or (p.activity != "asleep" and close < 6):
                heist["seen"].append(p.id)
    elif heist["stage"] == "going" and culprit.place == heist["place"]:
        heist["taken"] = village.minute
        heist["stage"] = "home"
        heist["where"] = {p.id: (p.place, p.activity) for p in village.living()}
        culprit.until = village.minute + 3
    elif heist["stage"] == "home" and culprit.place == culprit.home:
        heist["stage"] = "done"


def discover(village):
    """Morning comes, and somebody notices the gap on the shelf."""
    heist = village.heist
    culprit = village.people[heist["culprit"]]
    rng = village.rng
    place = village.map.places[heist["place"]]
    staff = [p for p in village.living() if p.job and village.workplace(p) == heist["place"]]
    constable = [p for p in village.living() if p.job == "constable"]
    finder = rng.choice([p for p in (staff or constable or village.living()) if p is not culprit] or [culprit])

    clue_words = {
        "hobby": f"Found at the scene: {words.HOBBIES[culprit.hobby][2]}.",
        "coat": f"A thread of {culprit.coat} wool was caught on the door latch.",
        "height": {"tall": "It was taken from the very top shelf, without a chair.",
                   "middling": "A smudged handprint on the door frame was at a very average height.",
                   "short": "A small stool had been dragged across the floor to reach it."}[culprit.height],
    }
    kinds = ["hobby", "coat", "height"]
    held_back = rng.choice(["coat", "height"])       # the clue only a witness can give you
    at_scene = [clue_words[k] for k in kinds if k != held_back]
    weather = village.weather["pm"]
    if weather in WET:
        at_scene.append("There were wet footprints, but there are always wet footprints.")
    witnesses = [pid for pid in heist["seen"] if village.people[pid].alive]
    if not witnesses:
        # Nobody was out, so the lightest sleeper nearby looked out of the window.
        others = [p for p in village.living() if village.is_adult(p) and p.home != culprit.home]
        others.sort(key=lambda p: abs(p.x - place["door"][0]) + abs(p.y - place["door"][1]))
        witnesses = [others[0].id]
    case = dict(id=village.new_id("case"), item=heist["item"], place=heist["place"], culprit=culprit.id,
                taken=heist["taken"], found=village.minute, finder=finder.id, clues=at_scene,
                held_back=held_back, witnesses=witnesses[:4], where=heist["where"],
                motive=rng.choice(words.MOTIVES), status="open", guesses=3, asked=[], accused=[])
    village.cases.append(case)
    for old in village.cases[:-3]:             # nobody will ever be asked about those nights again
        old.pop("where", None)
        old.pop("said", None)
    village.heist = None
    village.tell(f"{finder.name} arrived at {place['name']} to find that {heist['item']} had gone.",
                 "mystery", 9, [finder])


def open_case(village):
    return village.cases[-1] if village.cases and village.cases[-1]["status"] == "open" else None


def interview(village, person):
    """What somebody says when you ask them about the night in question."""
    case = open_case(village)
    if not case:
        return []
    if person.id not in case["asked"]:
        case["asked"].append(person.id)
    kept = case.setdefault("said", {})             # written down, so that nobody can change their story
    if person.id not in kept:
        kept[person.id] = _answers(village, case, person)
    return list(kept[person.id])


def _answers(village, case, person):
    culprit = village.people[case["culprit"]]
    clock = village.clock(case["taken"])
    said = []
    place, activity = case["where"].get(person.id, ("", ""))
    if person.id not in case["where"]:
        said.append("I wasn't even here. I was somewhere else entirely, and I have the bus ticket.")
        return said
    if person is culprit:
        said.append(f"At {clock}? In bed. Fast asleep. Why, who's been talking?")
    elif not village.is_adult(person):
        said.append("I was in bed, but I wasn't asleep, but don't tell.")
    elif place == person.home and activity == "asleep" and person.id in case["witnesses"]:
        said.append(f"I was in bed, but something woke me at about {clock}, so I looked out of the window.")
    elif place == person.home:
        said.append(f"At {clock} I was at home, {'fast asleep' if activity == 'asleep' else 'still up, as it happens'}.")
        others = [village.people[i] for i, (where, _) in case["where"].items()
                  if where == place and i != person.id and i != culprit.id]
        if others:
            said.append(f"{others[0].first} can vouch for me. Snoring like a tractor.")
    elif place:
        company = [village.people[i].name for i, (where, _) in case["where"].items()
                   if where == place and i != person.id and i != culprit.id]
        said.append(f"At {clock} I was at {village.place_name(place, person)}.")
        said.append(f"Ask {company[0]}, who was there too." if company else "On my own, I'm afraid. Convenient, I know.")
    else:
        said.append(f"At {clock} I was walking home, minding my own business.")
    if person.home == culprit.home and person is not culprit and village.is_adult(person):
        said.append("Funny thing, though. I'm sure I heard our front door go, late on.")
    if person.id in case["witnesses"]:
        if case["held_back"] == "coat":
            said.append(f"I did see somebody hurrying along in the dark. Couldn't see a face, but the coat was {culprit.coat}.")
        else:
            build = {"tall": "Tall, they were. Ducked under the lamp bracket.",
                     "middling": "Neither tall nor short. Annoyingly middling.",
                     "short": "A short person. I nearly took them for a child."}[culprit.height]
            said.append(f"I did see somebody hurrying along in the dark. {build}")
    elif person is not culprit and "honest" not in person.traits:
        foes = sorted((p for p in village.living() if p is not person and village.is_adult(p)),
                      key=lambda p: person.relations.get(p.id, 0))
        if foes and person.relations.get(foes[0].id, 0) < -8:
            said.append(f"If you ask me, it was {foes[0].name}. No evidence. I just don't like {foes[0].them}.")
    return said


def told(village, case):
    """Everything that you've been told about the latest one, in the order that you asked."""
    kept, people = case.get("said", {}), [village.people[i] for i in case["asked"] if i in village.people]
    return [dict(id=p.id, name=p.name, said=kept[p.id] if p.id in kept else _answers(village, case, p), fib=case["status"] != "open" and p.id == case["culprit"])
            for p in people if p.id in kept or "where" in case]


def explained(village, case):
    """How you could have known, once it's all over: what each clue told you, and who could have told you the rest."""
    culprit, found = village.people[case["culprit"]], []
    meant = {"hobby": f"Somebody who goes in for {culprit.hobby}", "coat": f"Somebody in a {culprit.coat} coat",
             "height": {"tall": "Somebody tall", "middling": "Somebody neither tall nor short", "short": "Somebody short"}[culprit.height]}
    for kind, sign in (("hobby", "Found at the scene"), ("coat", "A thread of"), ("height", "")):
        if kind == case["held_back"]:
            continue
        clue = next((c for c in case["clues"] if (c.startswith(sign) if sign else any(w in c for w in ("top shelf", "handprint", "stool")))), "")
        found.append(dict(clue=clue, means=meant[kind]))
    saw = [dict(id=i, name=village.people[i].name, asked=i in case["asked"]) for i in case["witnesses"] if i in village.people]
    heard = [dict(id=p.id, name=p.name, asked=p.id in case["asked"]) for p in village.living()
             if p.home == culprit.home and p is not culprit and village.is_adult(p) and p.id in case.get("where", {})]
    return dict(clues=found, saw=saw, seen=meant[case["held_back"]], heard=heard)


def casebook(village):
    """All the ones that are over, newest first, but not the one that's on the page already."""
    def one(c):
        day = village.date_of(c["found"])
        who = village.people[c["culprit"]]
        return dict(id=c["id"], item=c["item"], place=village.place_name(c["place"]), kind=village.map.places[c["place"]]["kind"], date=f"{day.day} {day:%B} {day.year}", culprit_id=who.id, culprit=who.name,
                    here=bool(who.alive and not who.left), solved=c["status"] == "solved", motive=c["motive"], clues=c["clues"])
    return [one(c) for c in village.cases[:-1][::-1] if c["status"] != "open"][:60]


def accuse(village, person):
    case = open_case(village)
    if not case or person.id in case["accused"]:
        return None
    case["accused"].append(person.id)
    culprit = village.people[case["culprit"]]
    if person is culprit:
        case["status"] = "solved"
        case["closed"] = village.minute
        village.solved += 1
        culprit.mood -= 10
        resident.noticed(village, culprit, -9, f"{{me}} found out who had taken {case['item']}")
        _tidings_reach_the_owner(village, case)
        village.tell(f"You worked it out: {culprit.name} took {case['item']}. {case['motive']} It has been returned.",
                     "mystery", 10, [culprit])
        return True
    case["guesses"] -= 1
    person.mood -= 15
    resident.noticed(village, person, -14, f"{{me}} accused {person.first} of taking {case['item']}")
    person.remember(village.minute, f"Was accused of taking {case['item']}. The nerve!")
    if case["guesses"] <= 0:
        give_up(village, "You ran out of guesses, and the constable went home for tea.")
    return False


def _owned_up(case):
    ways = ["{name} owned up to taking {item}.", "It was {name} who had taken {item}.", "{name} said that it might be worth looking under a certain bed, and there was {item}.", "{name} came in with {item}, and put it down without a word.",
            "{name} asked, in a general sort of way, what happens to people who take things like {item}.", "“All right,” said {name}, who had {item} in a wheelbarrow."]
    return ways[case["id"] % len(ways)]


def give_up(village, opening):
    case = village.cases[-1]
    culprit = village.people[case["culprit"]]
    case["status"] = "unsolved"
    case["closed"] = village.minute
    _tidings_reach_the_owner(village, case)
    village.tell(f"{opening} {_owned_up(case).format(name=culprit.name, item=case['item'])} {case['motive']}",
                 "mystery", 8, [culprit])
