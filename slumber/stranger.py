"""
The stranger: now and then somebody takes the room above the pub, and does not say why.

They stay for a fortnight or three weeks. Most days they go out and do something
peculiar, and if anybody sees it, it becomes a clue. Every clue fits several
explanations, but only one explanation fits every clue. The village forms its
own theories, which spread by conversation and are not always sensible. You may
have a theory too, and change it as often as you like until the truth comes out.
"""
from . import words

DAY = 1440
# Those who may take to the place and stay, if there is an empty cottage.
MIGHT_STAY = ("novelist", "relative", "actor", "birds")


def current(village):
    visit = village.visits[-1] if village.visits else None
    return visit if visit and visit["status"] == "here" else None


def new_day(village):
    visit = current(village)
    if visit:
        guest = village.people[visit["who"]]
        nights = (village.minute - visit["t"]) // DAY
        seen_enough = nights >= 14 and len(visit["clues"]) == len(visit["plan"])
        if visit["due"] is None and (seen_enough or nights >= 21):
            # A day's notice, so that everybody can place their bets.
            visit["due"] = village.minute + DAY + 11 * 60
            village.tell(f"{guest.name}, the stranger at the {_pub(village)}, has asked for the bill, and says everything "
                         f"will be explained tomorrow. Nobody is getting any work done.", "stranger", 7, [guest])
        elif visit["due"] is None:
            _plan_errand(village, visit)
        return
    # The first turns up fairly soon. After that, one or two a year is plenty.
    since = village.minute - village.visits[-1]["t"] if village.visits else None
    if (since is None and village.minute > 10 * DAY and village.rng.random() < 0.35) or \
            (since is not None and since > 90 * DAY and village.rng.random() < 1 / 120):
        arrive(village)


def _pub(village):
    """The pub's name, for use after the word "the"."""
    return village.names["pub"].removeprefix("The ")


def fitting(clues):
    """Which explanations are still possible, given the numbers of some clues?"""
    left = set(words.SECRETS)
    for number in clues:
        left &= set(words.SIGHTINGS[number][3])
    return left


def choose_clues(rng, secret):
    """Pick a few sightings which, taken together, fit this secret and no other."""
    possible = [i for i, s in enumerate(words.SIGHTINGS) if secret in s[3]]
    while True:
        plan = rng.sample(possible, min(5, len(possible)))
        if fitting(plan) == {secret}:
            return plan


def arrive(village, secret=None):
    rng, today = village.rng, village.today()
    recent = [v["secret"] for v in village.visits[-5:]]
    secret = secret or rng.choice([s for s in words.SECRETS if s not in recent])
    maker = village._maker()
    taken = {p.last for p in village.living()}
    guest = maker.person(today, rng.randint(28, 58), rng.choice([s for s in words.SURNAMES if s not in taken] or ["Smith"]), "pub")
    village.counters["person"] = maker.next_id
    guest.guest = True
    village._settle([guest])
    elders = [p for p in village.living() if p.age(today) > 45 and not p.guest]
    visit = dict(id=village.new_id("visit"), t=village.minute, who=guest.id, secret=secret, status="here", due=None,
                 plan=choose_clues(rng, secret), clues=[], errand=None, beliefs={}, guess="",
                 cousin=rng.choice(elders).id if elders else "")
    village.visits.append(visit)
    village.tell(f"A stranger has taken the room above the {_pub(village)}. The name in the register is {guest.name}, and "
                 f"under \u2018purpose of visit\u2019 it says {rng.choice(words.PURPOSES)}.", "stranger", 8, [guest])


def _plan_errand(village, visit):
    """Choose something odd to do today, and when. Things nobody saw will have to be done again."""
    done = [c["number"] for c in visit["clues"]]
    left = [n for n in visit["plan"] if n not in done]
    visit["errand"] = None
    # Leave some days quiet, so that the clues last out the fortnight.
    nights = (village.minute - visit["t"]) // DAY
    if not left or (len(done) > nights / 3 and village.rng.random() < 0.7):
        return
    number = village.rng.choice(left)
    place = words.SIGHTINGS[number][0]
    if place == "shop" and village.today().weekday() == 6:
        return
    start = village.rng.randint(18 * 60, 20 * 60) if place == "pub" else village.rng.randint(10 * 60, 13 * 60)
    visit["errand"] = dict(number=number, start=start, end=start + 160)
    village.people[visit["who"]].until = village.minute          # wake up with a purpose


def on_errand(village, person):
    """Where the stranger ought to be at the moment, as (place, activity, minutes), or None."""
    visit, now = current(village), village.minute % DAY
    if not visit or visit["who"] != person.id or not visit["errand"]:
        return None
    errand = visit["errand"]
    if errand["start"] <= now < errand["end"]:
        place, doing = words.SIGHTINGS[errand["number"]][:2]
        return place, doing, errand["end"] - now
    return None


def watch(village):
    """Called every ten minutes while a stranger is staying."""
    visit = current(village)
    if not visit:
        return
    guest = village.people[visit["who"]]
    if visit["due"] is not None:
        if village.minute >= visit["due"]:
            reveal(village, visit)
        return
    errand, now = visit["errand"], village.minute % DAY
    if not errand:
        return
    if now == errand["start"] // 10 * 10 + 10:
        guest.until = village.minute                              # time to go
    place, _, seen, fits = words.SIGHTINGS[errand["number"]]
    if guest.place != place or guest.activity != words.SIGHTINGS[errand["number"]][1]:
        return
    outside = village.map.places[place]["outdoors"]
    witnesses = [p for p in village.living() if p is not guest and p.age(village.today()) >= 8 and p.activity != "asleep"
                 and (p.place == place or (outside and abs(p.x - guest.x) + abs(p.y - guest.y) < 9
                                           and (not p.place or village.map.places[p.place]["outdoors"])))]
    if not witnesses or village.rng.random() < 0.4:
        return
    witness = village.rng.choice(witnesses)
    text = seen.format(name=guest.name, them=guest.them, their=guest.their, they=guest.they, pub=_pub(village))
    visit["clues"].append(dict(number=errand["number"], t=village.minute, by=witness.id, text=text))
    visit["errand"] = None
    guest.until = village.minute + 15
    for w in witnesses:
        if village.rng.random() < 0.7:
            visit["beliefs"][w.id] = village.rng.choice(fits)
    village.tell(f"{witness.name} saw {text}.", "stranger", 5, [witness, guest])


def compare_notes(village, a, b):
    """Two people meet, and conversation turns to the room above the pub."""
    visit = current(village)
    if not visit or visit["who"] in (a.id, b.id) or village.rng.random() > 0.3:
        return
    beliefs, rng = visit["beliefs"], village.rng
    one, other = beliefs.get(a.id), beliefs.get(b.id)
    if not one and not other:
        return
    if one and other and rng.random() < 0.7:
        return                                                    # neither will be told
    speaker, listener = (a, b) if one and (not other or rng.random() < 0.5) else (b, a)
    theory = beliefs[speaker.id]
    silly = 0.035 + 0.05 * ("dreamy" in listener.traits) + 0.04 * ("chatty" in speaker.traits)
    beliefs[listener.id] = rng.choice(list(words.WILD_THEORIES)) if rng.random() < silly else theory


def theory_name(key):
    return words.SECRETS[key]["guess"] if key in words.SECRETS else words.WILD_THEORIES[key]


def theories(village, visit):
    """What the village thinks: [theory, how many believe it], most popular first."""
    counts = {}
    for who, key in visit["beliefs"].items():
        if village.people[who].alive or visit["status"] != "here":
            counts[key] = counts.get(key, 0) + 1
    return sorted(([theory_name(k), n] for k, n in counts.items()), key=lambda c: (-c[1], c[0]))


def reveal(village, visit):
    """The truth comes out, at eleven in the morning, over the good coffee."""
    rng, guest, secret = village.rng, village.people[visit["who"]], visit["secret"]
    cousin = village.people.get(visit["cousin"])
    if not cousin or not cousin.alive:
        cousin = rng.choice([p for p in village.living() if village.is_adult(p) and p is not guest])
    story = words.SECRETS[secret]["reveal"].format(
        name=guest.name, first=guest.first, they=guest.they, them=guest.them, their=guest.their, cousin=cousin.name,
        cousin_first=cousin.first, village=village.names["village"], pub=_pub(village))
    visit["status"], visit["answer"] = "known", story
    visit["beliefs"] = {k: v for k, v in visit["beliefs"].items() if village.people[k].alive}
    village.tell(f"The stranger at the {_pub(village)} has been explained. {story}", "stranger", 10, [guest])

    knew = [village.people[i] for i, key in visit["beliefs"].items() if key == secret]
    thought = theories(village, visit)
    if not knew:
        village.tell("Nobody in the village had guessed the truth about the stranger. Several people now say they had.",
                     "stranger", 5)
    elif len(knew) <= 3:
        said = " and ".join(p.name for p in knew[:2])
        village.tell(f"{said} had been right about the stranger all along, and will be mentioning it.", "stranger", 5, knew)
        for p in knew:
            p.mood += 15
    if thought and thought[0][0] != words.SECRETS[secret]["guess"]:
        village.tell(f"Most of the village had been certain that the stranger was {thought[0][0]}. The subject has been changed.",
                     "stranger", 4)

    empty = [h for h in village.homes() if h not in {p.home for p in village.living()}]
    if secret == "relative":
        for one, other in ((cousin, guest), (guest, cousin)):
            village.recall(one, other, 40, f"{guest.first} turned out to be {cousin.first}'s long-lost cousin")
    if empty and secret in MIGHT_STAY and rng.random() < 0.6:
        guest.guest, guest.home = False, empty[0]
        guest.until = village.minute
        village.tell(f"{guest.name} is not going home after all, and has taken {village.place_name(empty[0])}.",
                     "arrival", 9, [guest])
    else:
        village._departs(guest, "back to wherever it was")
        # Nobody needs to carry an opinion of them about for ever.
        guest.relations = {}
        for p in village.living():
            p.relations.pop(guest.id, None)


def guess(village, key):
    """Your own theory. It can be changed until the bill is paid."""
    visit = current(village)
    if not visit or key not in words.SECRETS:
        return False
    visit["guess"] = key
    return True
