"""
The village band, which has five people in it and will play whatever you write.

A tune is four bars of eight, written as thirty-two letters: C D E F G A B c d e, from low to
high, and a full stop for a place where nothing begins. "C.D.E.C." is the start of Frère
Jacques. Because it is only letters, you can copy it out and send it to somebody else.

The players are real people, and they play the way that they are: somebody who gets up early
comes in early. The noise is made in web/band.js. Once the village has taken to a tune it is
on the wireless as well.
"""
import random

DAY = 1440
STEPS = 32
NOTES = "CDEFGABcde"
PACES = [("Slow", .3), ("Steady", .22), ("Brisk", .16)]              # how long each step lasts, in seconds
LONGEST_NAME = 30
FEWEST = 4
PARTS = [("cornet", "The tune"), ("horn", "The bits in between"), ("euphonium", "The oom"), ("drum", "The drum"), ("triangle", "The triangle")]

# All of these have belonged to everybody for a very long time.
TUNES = {
    "Ode to Joy": "E.E.F.G.G.F.E.D.C.C.D.E.E..DD...",
    "Twinkle, Twinkle": "C.C.G.G.A.A.G...F.F.E.E.D.D.C...",
    "Frère Jacques": "C.D.E.C.C.D.E.C.E.F.G...E.F.G...",
    "Mary Had a Little Lamb": "E.D.C.D.E.E.E...D.D.D...E.G.G...",
    "London Bridge": "G..AG.F.E.F.G...D.E.F...E.F.G...",
    "Good King Wenceslas": "F.F.F.G.F.F.C...D.C.D.E.F...F...",
}
MARCHES = ["The {village} March", "The {river} Waltz, in Four", "The Duck Pond Shuffle", "The Late Bus", "A Bun Before Bedtime", "The {pub} Polka", "Mind the Puddle", "The Lane in the Rain"]

# How somebody plays. "{they}" is their first name.
WAYS = {
    "chatty": "{they} puts in a few extra, in case anybody was getting bored.", "nosy": "{they} is always a moment behind, from reading everybody else’s music.",
    "kind": "{they} plays quietly, so that the others can be heard.", "grumpy": "{they} plays loudly, and does not see why not.",
    "shy": "{they} can hardly be heard, and would like to keep it that way.", "proud": "{they} adds a twiddle wherever there is room for one.",
    "dreamy": "{they} forgets to come in, now and then.", "tidy": "{they} is exactly in time, and knows who isn’t.",
    "daring": "{they} goes for the high one at the end. It is not written down anywhere.", "honest": "{they} plays a wrong note sometimes, and always owns up.",
    "early": "{they} comes in early.", "nightowl": "{they} comes in late, and is better after nine in the evening.",
}
TAKEN = ["The band played “{name}” on the green, and {who} was heard humming it in the shop.", "“{name}” was played on the green. {who} asked for it again, and then asked for it to stop.",
         "The band has learnt “{name}”. {who} says that it is stuck, and points at one ear.", "“{name}” is the village tune now. {who} has whistled it at a goose."]


def _able(village, p):
    return p.alive and village.is_adult(p) and not (p.guest or p.visiting or p.you)


def players(village):
    """Who is in it. Somebody new joins when somebody leaves, and gets whichever instrument is left."""
    kept = [i if i in village.people and _able(village, village.people[i]) else None for i in (village.band or {}).get("players", [None] * len(PARTS))]
    dice, spare = random.Random(f"band {village.seed}"), [p for p in village.living() if _able(village, p) and p.id not in kept]
    dice.shuffle(spare)
    for n, who in enumerate(kept):
        if who is None and spare:
            # It is a better band if they don't all play in the same way.
            ways = {_way(village.people[i]) for i in kept if i}
            kept[n] = min(spare, key=lambda p: _way(p) in ways).id
            spare = [p for p in spare if p.id != kept[n]]
    return kept


def _way(person):
    return next((t for t in person.traits if t in WAYS), "tidy")


def _checked(tune, pace):
    if type(tune) is not str or len(tune) != STEPS or set(tune) - set(NOTES + "."):
        raise ValueError("the band can’t read that. It should be thirty-two letters from C to e, with full stops for the gaps")
    if type(pace) is not int or not 0 <= pace < len(PACES):
        raise ValueError("the band only has three speeds")
    return tune, pace


def keep(village, tune, pace):
    """Leave it on the music stand, so that it is still there next time."""
    tune, pace = _checked(tune, pace)
    village.band = dict(village.band or dict(chosen=None, day=-1), tune=tune, pace=pace, players=players(village))
    return {}


def choose(village, tune, pace, name):
    """Make it the village tune."""
    tune, pace = _checked(tune, pace)
    name = " ".join(name.split()) if type(name) is str else ""
    if not name or len(name) > LONGEST_NAME or not name.isprintable():
        raise ValueError(f"it needs a name, of up to {LONGEST_NAME} letters")
    if sum(n != "." for n in tune) < FEWEST:
        raise ValueError("the band feels that there ought to be a little more of it")
    keep(village, tune, pace)
    village.band["chosen"] = dict(name=name, tune=tune, pace=pace)
    today = village.minute // DAY
    if village.band["day"] != today:                 # once a day is news, and twice is showing off
        village.band["day"] = today
        dice, others = random.Random(f"band {village.seed} {today}"), [p for p in village.living() if _able(village, p) and p.id not in village.band["players"]]
        if others:
            who = dice.choice(others)
            village.tell(dice.choice(TAKEN).format(name=name, who=who.name), "village", 4, [who])
    return {}


def air(village):
    """The village tune, as it goes out on the wireless, or nothing. It is written the way that the other records are."""
    chosen = (village.band or {}).get("chosen")
    if not chosen:
        return None
    steps, notes = chosen["tune"], []
    for step in steps:
        if step != "." or not notes:
            notes.append([step if step != "." else "z", 1])
        else:
            notes[-1][1] += 1
    return dict(tune=chosen["name"], abc="".join(f"{note}{long}" for note, long in notes), beat=PACES[chosen["pace"]][1])


def page(village):
    band, who = village.band or {}, [village.people[i] for i in players(village) if i]
    names = [m.format(village=village.names["village"], river=village.names["river"], pub=village.names["pub"].replace("The ", "", 1)) for m in MARCHES]
    return dict(notes=NOTES, steps=STEPS, paces=[dict(name=n, beat=b) for n, b in PACES], tune=band.get("tune") or TUNES["Ode to Joy"], pace=band.get("pace", 1), chosen=band.get("chosen"),
                tunes=[dict(name=n, tune=t) for n, t in TUNES.items()], names=names, longest=LONGEST_NAME,
                players=[dict(id=p.id, name=p.name, first=p.first, coat=p.coat, hat=p.hat, height=p.height, age=p.age(village.today()), part=part, does=does, way=_way(p), says=WAYS[_way(p)].format(they=p.first))
                         for p, (part, does) in zip(who, PARTS)])
