"""Your own front garden, if you live here.

There is room for six things, three on each side of the path. They come up at the time of year that they come up in
England, and then they come up again every year until you want something else there. Everything takes four weeks to
settle in. Nothing has to be watered, because this is England.

The thing to do is to choose six that take turns, so that there is something out in every month of the year.
You can also cut a bunch, and take it round to somebody. The drawing of it belongs to web/garden.js.
"""

import random

from . import resident

DAY = 1440
BEDS = 6
SETTLE = 28                    # days
YEAR = 12                      # months in a row with something out, for a star
BUNCH = 7                      # days between bunches

# What it is called, the months that it is out, what it says on the packet, and what is said when it comes out.
PLANTS = {
    "snowdrop": ("Snowdrops", (1, 2), "Come up through anything.", "{me}’s snowdrops are out. {a} has gone down on both knees to look at them, and has had to be helped up."),
    "crocus": ("Crocuses", (2, 3), "Sparrows hate the yellow ones.", "{me}’s crocuses have come up. {a} trod on one, and has written to it."),
    "daffodil": ("Daffodils", (3, 4), "Cheerful. Will not be told.", "{me}’s daffodils are out, and are all looking at {a}’s house. {a} has drawn the curtains."),
    "tulip": ("Tulips", (4, 5), "Stand up straight, and then one day don’t.", "{me}’s tulips are out, and standing in a line. {a} has inspected them."),
    "wallflower": ("Wallflowers", (4, 5), "Smell better than they look, and know it.", "{me}’s wallflowers are out. {a} has walked past them four times, breathing in."),
    "foxglove": ("Foxgloves", (6, 7), "Full of bees. Knock first.", "{me}’s foxgloves are out. {a} heard one humming, and has apologised to it."),
    "rose": ("Roses", (6, 7, 8), "Never forget an insult.", "{me}’s roses are out. {a} leaned over to smell one, and is still attached."),
    "sunflower": ("Sunflowers", (8, 9), "Will look in at the bedroom window.", "{me}’s sunflowers are out, and can see into {a}’s garden. {a} waved."),
    "dahlia": ("Dahlias", (8, 9, 10), "As big as a hat. Look like one.", "{me}’s dahlias are out. {a} says that they’re a bit much, and has asked for a cutting."),
    "daisy": ("Michaelmas daisies", (9, 10), "Have waited until everybody else had finished.", "{me}’s Michaelmas daisies are out. {a} says that’s the summer gone, then."),
    "nerine": ("Nerines", (10, 11), "Bright pink, in the fog. Nobody knows why.", "{me}’s nerines are out, in the drizzle, in bright pink. {a} thought that somebody had left the light on."),
    "hellebore": ("Christmas roses", (12, 1), "Will look at the floor, not at you.", "{me}’s Christmas roses are out. {a} has been lying on the path, so as to see their faces."),
}
LIKED = {
    "nosy": "{a} was very pleased, and has asked who else was getting some.", "kind": "{a} has put them in the best jug, and has given you a cake.", "grumpy": "{a} said that they would only die. They are in the window, where everybody can see them.",
    "proud": "{a} is telling people about an admirer.", "honest": "{a} says that nobody has ever done that before, and had to go and look at the kettle.", "chatty": "{a} thanked you until about half past four.",
    "shy": "{a} took them, and shut the door, and then opened it again and said thank you.", "dreamy": "{a} has gone out for a walk with them.", "tidy": "{a} has arranged them by height.",
    "daring": "{a} has put one behind each ear.", "early": "{a} was up, and had seen you cutting them.", "nightowl": "{a} came to the door in a dressing gown, and was delighted, in a dressing gown.",
}


def _new(me):
    return dict(you=me.id, beds=[None] * BEDS, month=0, run=0, best=0, bunch=-99)


def _ours(village):
    """The garden, if it belongs to whoever you are now."""
    book = village.garden
    return book if book and village.you and book["you"] == village.you["id"] else None


def stage(village, bed):
    """Just planted, only leaves, or out."""
    if village.minute // DAY - bed["since"] < SETTLE:
        return "new"
    return "out" if village.today().month in PLANTS[bed["plant"]][1] else "green"


def _month(village):
    return village.today().year * 12 + village.today().month


def watch(village):
    """See whether anything has come out, and count the months."""
    book = _ours(village)
    if not book or village.minute % DAY < 9 * 60:
        return
    out = [bed for bed in book["beds"] if bed and stage(village, bed) == "out"]
    if out and book["month"] != _month(village):
        book["run"] = book["run"] + 1 if book["month"] == _month(village) - 1 else 1
        book["month"], book["best"] = _month(village), max(book["best"], book["run"])
        if book["run"] == YEAR:
            me = resident.you(village)
            village.tell(f"There has been something out in {me.name}’s front garden for twelve months in a row. People have been setting their calendars by it.", "resident", 6, [me])
    for bed in out:
        # Each says so once, when it comes out, and not again until next year.
        season = village.today().year + (PLANTS[bed["plant"]][1][0] == 12 and village.today().month < 12) * -1
        if bed["said"] == season:
            continue
        bed["said"] = season
        me = resident.you(village)
        near = sorted((p for p in village.living() if p is not me and village.is_adult(p) and not (p.guest or p.visiting)), key=lambda p: p.id)
        if me.alive and near:
            a = random.Random(f"garden {village.seed} {season} {bed['plant']}").choice(near)
            for other in out:
                other["said"] = season if other["plant"] == bed["plant"] else other["said"]
            village.tell(PLANTS[bed["plant"]][3].format(me=me.name, a=a.first).replace(a.first, a.name, 1), "nature", 3, [me, a])


def _bed(book, n):
    if type(n) is not int or not 0 <= n < BEDS:
        raise ValueError("that is the path")
    return n


def plant(village, n, what):
    """Put something in, or take it out if it is nothing."""
    me = resident.at_home(village)
    book = _ours(village) or _new(me)
    n = _bed(book, n)
    if what is not None and (type(what) is not str or what not in PLANTS):
        raise ValueError("the shop hasn’t got any of those")
    was = book["beds"][n]
    if what is None and not was:
        raise ValueError("there is nothing in there but a worm")
    if was and was["plant"] == what:
        raise ValueError("that is what is in there")
    village.garden = book
    book["beds"][n] = None if what is None else dict(plant=what, since=village.minute // DAY, said=0)
    if what is None:
        return f"You have dug up the {PLANTS[was['plant']][0].lower() if was['plant'] not in ('daisy', 'hellebore') else PLANTS[was['plant']][0]}. A robin came to see what you had found."
    months = PLANTS[what][1]
    sooner = " They will need four weeks to settle in first." if village.today().month in months else ""
    return f"They’re in. {PLANTS[what][2]}{sooner}"


def _can_cut(village, book):
    return [n for n, bed in enumerate(book["beds"]) if bed and stage(village, bed) == "out"] if village.minute // DAY - book["bunch"] >= BUNCH else []


def cut(village, n, who):
    """Take a bunch round to somebody."""
    me, book = resident.at_home(village), _ours(village)
    if not book or not book["beds"][_bed(book, n)]:
        raise ValueError("there is nothing in there but a worm")
    if stage(village, book["beds"][n]) != "out":
        raise ValueError("you would be giving somebody some leaves")
    if n not in _can_cut(village, book):
        raise ValueError("leave a few for the garden. You can cut some more in a day or two")
    p = village.people.get(who) if type(who) is str else None
    if not p or not p.alive or p is me or p.guest or p.visiting or p.age(village.today()) < 6:
        raise ValueError("they aren’t in")
    book["bunch"] = village.minute // DAY
    name = PLANTS[book["beds"][n]["plant"]][0]
    name = name if book["beds"][n]["plant"] in ("daisy", "hellebore") else name.lower()
    resident.noticed(village, p, 9, f"{{me}} came round with some {name}")
    dice = random.Random(f"bunch {village.seed} {book['bunch']} {p.id}")
    said = LIKED[dice.choice(p.traits)].format(a=p.first)
    village.tell(f"{me.name} took some {name} round to {p.name}. {said}", "resident", 4, [me, p])
    return f"You took some {name} round to {p.name}. {said}"


def on_the_map(village):
    """What there is to see from the road."""
    book = _ours(village)
    if not book or not any(book["beds"]):
        return None
    return dict(place=resident.you(village).home, beds=[[bed["plant"], stage(village, bed)] if bed else None for bed in book["beds"]])


def is_open(village):
    """Whether there is any room, or anything to cut."""
    return bool(village.you) and resident.you(village).alive


def tally(village):
    """How many months there has been something out for, and whether it has ever been a whole year."""
    best = village.garden["best"] if village.garden else 0
    return best, best >= YEAR


def page(village):
    if not is_open(village):
        return dict(here=False, away=bool(village.you))
    me, book = resident.you(village), _ours(village) or _new(resident.you(village))
    beds = [dict(plant=bed["plant"], stage=stage(village, bed), name=PLANTS[bed["plant"]][0], left=max(0, SETTLE - village.minute // DAY + bed["since"])) if bed else None for bed in book["beds"]]
    settled = {month for bed in book["beds"] if bed for month in PLANTS[bed["plant"]][1]}
    people = sorted((p for p in village.living() if p is not me and not (p.guest or p.visiting) and p.age(village.today()) >= 6), key=lambda p: (p.first, p.id))
    running = book["run"] if book["month"] >= _month(village) - 1 else 0
    return dict(here=True, away=False, place=me.home, name=village.place_name(me.home), month=village.today().month, beds=beds, months=[month in settled for month in range(1, 13)],
                plants=[dict(key=key, name=name, months=list(months), text=text) for key, (name, months, text, _) in PLANTS.items()], cut=_can_cut(village, book), wait=max(0, BUNCH - village.minute // DAY + book["bunch"]),
                people=[[p.id, p.name] for p in people], run=running, best=book["best"], need=YEAR)
