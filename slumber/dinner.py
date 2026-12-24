"""
Christmas dinner, at one o'clock on the day itself.

Nobody eats alone. Anybody who lives by themselves is asked to whichever table
is fondest of them, and that goes for strangers at the pub as well. There are
two crackers for every three people, and every cracker has a joke in it.

All of this uses dice of its own, so that a village that has never got as far
as Christmas is no different for having it to look forward to.
"""
import random

from . import visiting, words

DAY = 1440
ASKED, SIT, SERVED, DONE = 11 * 60 + 30, 12 * 60, 12 * 60 + 45, 14 * 60 + 20      # invitations, off home, sprouts, no more pudding
SEATS = 9                      # with the piano stool


def is_the_day(village):
    today = village.today()
    return (today.month, today.day) == (12, 25)


def _dice(village, *what):
    return random.Random(f"dinner {village.seed} {village.today().year} {what}")


def _plan(village):
    """Who is sitting where: {home: [who, ...]}, with the people who live there first."""
    dice, tables, alone = _dice(village, "plan"), {}, []
    for p in village.living():
        if p.id in visiting.away(village):
            continue
        tables.setdefault(p.home, []).append(p.id)
    for home in list(tables):
        # The pub is not a home, whatever some people's families say.
        if len(tables[home]) == 1 or home not in village.homes():
            alone += tables.pop(home)
    if not tables and alone:
        host = next((i for i in alone if village.people[i].home in village.homes()), None)
        if host:
            alone.remove(host)
            tables[village.people[host].home] = [host]
    guests = []
    for who in alone:
        free = [h for h in tables if len(tables[h]) < SEATS]
        if not free:
            continue
        lonely = village.people[who]
        warmth = {h: sum(village.people[i].relations.get(who, 0) + lonely.relations.get(i, 0) for i in tables[h]) / len(tables[h])
                  - 6 * len(tables[h]) + dice.random() for h in free}
        home = max(free, key=warmth.get)
        tables[home].append(who)
        guests.append(who)
    village.dinner = dict(day=village.minute // DAY, tables=tables, guests=guests, pulled={})


def current(village):
    """Today's tables, if it is Christmas and they have been laid."""
    dinner = village.dinner
    return dinner if dinner and dinner["day"] == village.minute // DAY else None


def seat(village, person):
    """Where this person should be eating, if they should be eating now."""
    dinner = current(village)
    if not dinner or not SIT <= village.minute % DAY < DONE:
        return None
    return next((home for home, who in dinner["tables"].items() if person.id in who), None)


def serving(village):
    """The cottages where somebody has sat down."""
    dinner = current(village)
    if not dinner or not SERVED <= village.minute % DAY < DONE:
        return []
    return [home for home, who in dinner["tables"].items() if at_table(village, home)]


def at_table(village, home):
    dinner = current(village)
    return [p for p in map(village.people.get, dinner["tables"].get(home, [])) if p and p.alive and p.place == home] if dinner else []


def watch(village):
    """Called every ten minutes."""
    if not is_the_day(village):
        return
    now = village.minute % DAY
    if now >= ASKED and now < DONE and not current(village):
        _plan(village)
        _announce(village)
    if now == SIT and current(village):
        for who in sum(current(village)["tables"].values(), []):
            person = village.people[who]
            person.until = village.minute
            if person.going and person.alive:          # somebody already out for a walk has to be turned round
                village._decide(person)
    if now == DONE and current(village):
        _washing_up(village)


def _announce(village):
    guests = [village.people[i] for i in village.dinner["guests"]]
    if not guests:
        return
    names = [g.name for g in guests[:3]]
    if len(guests) > 3:
        names[2:] = [f"{len(guests) - 2} others"]
    said = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
    village.tell(f"{said} would have been on their own for Christmas dinner, so "
                 f"other people have laid extra places and will not hear a word about it.", "christmas", 6, guests)


def _washing_up(village):
    dinner, dice = current(village), _dice(village, "afterwards")
    for who in dinner["guests"]:
        home = next(h for h, there in dinner["tables"].items() if who in there)
        guest = village.people[who]
        for other in at_table(village, home):
            if other is not guest and guest.alive and other.home == home:
                village.recall(guest, other, 8, f"{other.first} shared a Christmas dinner with {guest.first}")
    homes = [h for h in dinner["tables"] if at_table(village, h)]
    if homes:
        home = dice.choice(homes)
        cook = dice.choice([p for p in at_table(village, home) if village.is_adult(p)] or at_table(village, home))
        village.tell(dice.choice(words.DINNERS).format(cook=cook.name, first=cook.first, home=village.place_name(home)), "christmas", 6, [cook])


# ---------------------------------------------------------------------------
# Crackers
# ---------------------------------------------------------------------------
def crackers_left(village, home):
    dinner = current(village)
    if not dinner or home not in dinner["tables"]:
        return 0
    return max(1, len(dinner["tables"][home]) * 2 // 3) - dinner["pulled"].get(home, 0)


def pull(village, home):
    """Two people take an end each. One gets the hat and the prize, and everybody gets the joke."""
    if home not in serving(village):
        raise ValueError("there is nobody at the table")
    if crackers_left(village, home) <= 0:
        raise ValueError("there are no crackers left")
    there, dinner = at_table(village, home), current(village)
    number = dinner["pulled"].get(home, 0)
    dice = _dice(village, home, number)
    ends = dice.sample(there, min(2, len(there)))
    winner = ends[0]
    # The same joke never turns up twice on one day, because every table has its own part of the pile.
    pile = words.CRACKERS[:]
    _dice(village, "jokes").shuffle(pile)
    before = sum(max(1, len(who) * 2 // 3) for h, who in dinner["tables"].items() if list(dinner["tables"]).index(h) < list(dinner["tables"]).index(home))
    joke = pile[(before + number) % len(pile)]
    dinner["pulled"][home] = number + 1
    critic = dice.choice(there)
    mood = next((t for t in ("grumpy", "kind", "shy", "chatty") if t in critic.traits), "")
    if critic.age(village.today()) < 11:
        mood = "small"
    winner.mood += 4
    how = f"{ends[0].first} and {ends[1].first} take an end each." if len(ends) > 1 else f"{winner.first} pulls it alone, with both hands, and wins."
    return dict(how=how, winner=dict(id=winner.id, name=winner.name), first=winner.first, prize=dice.choice(words.CRACKER_PRIZES), ask=joke[0], answer=joke[1],
                said=dice.choice(words.GROANS[mood]).format(name=critic.first), left=crackers_left(village, home))
