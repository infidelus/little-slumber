"""
Secret Santa. Names are drawn a week before Christmas, and everybody finds out
what they have been given on Christmas afternoon.

People give what they would like themselves, which is where the trouble starts.
And if somebody was given a thing they did not want last year, it may well be
back this year, on its way to somebody else.
"""
from . import words

OPENING_TIME = 14 * 60 + 30


def this_year(village):
    """This winter's presents, from the draw until Twelfth Night. Otherwise None."""
    today, swap = village.today(), village.presents
    if not swap:
        return None
    if today.year == swap["year"] or (today.year == swap["year"] + 1 and (today.month, today.day) <= (1, 5)):
        return swap
    return None


def new_day(village):
    today = village.today()
    drawn = village.presents and village.presents["year"] == today.year
    if today.month == 12 and 17 <= today.day <= 24 and not drawn:
        draw_names(village)


def draw_names(village):
    """Everybody gives to the next person round a shuffled circle, so nobody is left out or gets themselves."""
    rng, today = village.rng, village.today()
    circle = [p for p in village.living() if p.age(today) >= 5]
    if len(circle) < 3:
        return
    rng.shuffle(circle)
    # Last year's failures, still in the cupboard.
    unwanted = {g["to"]: g for g in (village.presents or {}).get("gifts", []) if g.get("liked") == 0}
    ordinary = words.GIFTS["anybody"][:]
    rng.shuffle(ordinary)
    gifts = []
    for i, giver in enumerate(circle):
        to, again = circle[(i + 1) % len(circle)], ""
        old = unwanted.get(giver.id)
        if old and rng.random() < 0.6:
            gift, parcel, again = old["gift"], old["parcel"], old["by"]
        elif rng.random() < 0.55:
            gift, parcel = rng.choice(words.GIFTS[giver.hobby])
        else:
            gift, parcel = ordinary.pop() if ordinary else rng.choice(words.GIFTS["anybody"])
        gifts.append(dict(by=giver.id, to=to.id, gift=gift, parcel=parcel, again=again, hobby=giver.hobby))
    village.presents = dict(year=today.year, gifts=gifts, opened=False)
    if village.you:
        _offer(village, village.you["id"])
    village.tell(f"Names have been drawn for the village Secret Santa. {len(gifts)} people have been told to keep a secret, "
                 f"and {rng.randint(2, 5)} have.", "christmas", 6)


def join(village, person):
    """Somebody has moved in after the draw. Squeeze them into the circle."""
    swap = this_year(village)
    if not swap or swap["opened"] or not swap["gifts"]:
        return
    link = village.rng.choice(swap["gifts"])
    gift, parcel = village.rng.choice(words.GIFTS["anybody"])
    swap["gifts"].append(dict(by=person.id, to=link["to"], gift=gift, parcel=parcel, again="", hobby=""))
    link["to"] = person.id
    _offer(village, person.id)


def _offer(village, who):
    """You are the one person who gets to choose. One of these is a safer bet than the others."""
    rng, swap = village.rng, village.presents
    to = village.people[next(g["to"] for g in swap["gifts"] if g["by"] == who)]
    options = [(*rng.choice(words.GIFTS[to.hobby]), to.hobby)]
    options += [(*item, "") for item in rng.sample(words.GIFTS["anybody"], 4)]
    rng.shuffle(options)
    swap["options"] = [list(o) for o in options]


def choose(village, number):
    swap = this_year(village)
    if not swap or swap["opened"] or not village.you or not 0 <= number < len(swap.get("options", [])):
        raise ValueError("too late")
    mine = next(g for g in swap["gifts"] if g["by"] == village.you["id"])
    mine["gift"], mine["parcel"], mine["hobby"] = swap["options"][number]
    mine["again"] = ""
    swap["chosen"] = number


def watch(village):
    """Called every ten minutes."""
    today, swap = village.today(), village.presents
    if swap and not swap["opened"] and (today.month, today.day) == (12, 25) and today.year == swap["year"] \
            and village.minute % 1440 >= OPENING_TIME:
        open_presents(village, swap)


def open_presents(village, swap):
    rng = village.rng
    swap["opened"] = True
    # Anybody who has left the village since the draw takes their secret with them.
    swap["gifts"] = [g for g in swap["gifts"] if village.people[g["by"]].alive and village.people[g["to"]].alive]
    tales = []
    for g in swap["gifts"]:
        giver, to = village.people[g["by"]], village.people[g["to"]]
        delight = rng.gauss(0.25, 0.8) + to.relations.get(giver.id, 0) / 70
        delight += 1.2 * (to.hobby == g["hobby"]) + 0.5 * ("kind" in to.traits) - 0.6 * ("grumpy" in to.traits)
        if g["again"] == to.id:
            delight = -3                      # it was a present from them in the first place
        g["liked"] = 2 if delight > 1 else 1 if delight > -0.35 else 0
        g["said"] = rng.choice(words.THANKS[g["liked"]])
        to.mood += (-6, 4, 14)[g["liked"]]
        if g["again"] == to.id:
            g["said"] = "I gave you that"
            village.recall(to, giver, -22, f"{giver.first} gave {to.first} {g['gift']}, which {to.first} had given {giver.first} the year before")
            tales.append((3, f"{to.name} unwrapped {g['gift']} from {giver.name}, and recognised it. {to.first} had given it "
                             f"to {giver.first} last Christmas.", [to, giver]))
        elif g["liked"] == 2:
            village.recall(to, giver, 16, f"{giver.first} gave {to.first} {g['gift']} for Christmas")
            tales.append((1, f"{to.name} was given {g['gift']} by {giver.name}, and had to go and stand in the kitchen for a "
                             f"moment.", [to, giver]))
        elif g["liked"] == 0:
            village.recall(to, giver, -9, f"{giver.first} gave {to.first} {g['gift']} for Christmas")
            tales.append((2, f"{to.name} was given {g['gift']} by {giver.name}. \u201c{g['said']},\u201d said {to.first}, after "
                             f"a pause.", [to, giver]))
    pleased, not_so = ((words.NUMBERS[n] if n < len(words.NUMBERS) else str(n)) for n in (sum(g["liked"] == how for g in swap["gifts"]) for how in (2, 0)))
    village.tell(f"The Secret Santa presents have been opened. {pleased.capitalize()} of them went down very well, "
                 f"and {not_so} got a \u2018you shouldn't have\u2019 that was meant.", "christmas", 7)
    rng.shuffle(tales)
    told = [next((t for t in tales if t[0] == sort), None) for sort in (3, 2, 1)]
    for tale in filter(None, told):
        village.tell(tale[1], "christmas", 6, tale[2])


def under_the_tree(village):
    """What you are allowed to know, for the browser. Before the day itself, that is only the shape of the parcels."""
    swap = this_year(village)
    if not swap:
        return None

    def named(who):
        return dict(id=who, name=village.people[who].name)

    here = [g for g in swap["gifts"] if village.people[g["to"]].alive and village.people[g["by"]].alive]
    if not swap["opened"]:
        yours = next((g for g in here if village.you and g["by"] == village.you["id"]), None)
        choice = dict(to=named(yours["to"]), options=[o[0] for o in swap["options"]], chosen=swap.get("chosen", -1)) \
            if yours and swap.get("options") else None
        return dict(opened=False, choice=choice, parcels=sorted((dict(to=named(g["to"]), parcel=g["parcel"]) for g in here),
                                                 key=lambda g: g["to"]["name"]))
    order = sorted(here, key=lambda g: (g["again"] != g["to"], g["liked"], village.people[g["to"]].name))
    return dict(opened=True, parcels=[dict(to=named(g["to"]), by=named(g["by"]), gift=g["gift"], said=g["said"],
                                           liked=g["liked"]) for g in order])
