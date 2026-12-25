"""
The sheep at Far Field, and the dog.

There are seven sheep, and each has a name. One of them, which is a different one every
day, has ideas of its own. You have two minutes to get them all into the pen, and may have
as many goes as you like, because the farmer has gone in for a cup of tea.

The sheep themselves live in the browser (see web/sheepdog.js), since they have to be thought
about sixty times a second. This decides what the field looks like today, and remembers how
you got on. It uses dice of its own, so that nothing else depends on it.
"""
import math
import random

from . import words

DAY = 1440
OPEN, SHUT = 7 * 60, 20 * 60   # or whenever it is dark
FLOCK = 7
LIMIT = 120                    # seconds
WIDE, HIGH = 372, 270          # the size of the field; sheepdog.js has these as well
ROSETTES = ((45, "red"), (75, "blue"), (LIMIT, "yellow"))
NAMES = ["Doris", "Maud", "Mint", "Sir Brian", "Ewena", "Barbara", "Number Nine", "Lady Jane", "Cardigan", "Mutton Jeff", "The Duchess", "Nigel", "Woolworth", "Trevor", "Dolly", "Gravy", "Ramsay", "Beryl's Friend", "Tuesday", "Hugh"]
DOGS = ["Moss", "Fly", "Gyp", "Nell", "Tess", "Jess", "Bess", "Roy", "Meg", "Glen"]

ALL_IN = ["All seven. {dog} has gone to lie down, and would like you to have seen that.", "All seven, and {dog} counted them. Twice.", "All in. {odd} went last, and is telling the others that it was on purpose.", "Every one of them. {farmer} looked out of the window, and nodded, which is a lot."]
NEARLY = ["All but one. {odd} is looking at you from behind a tree.", "Six out of seven. {dog} is pretending that there were only ever six.", "Six. The other one says that nobody told them."]
SOME = ["{n}. The rest are still thinking about it.", "{n}, and {dog} won’t look at you.", "{n} of them. {farmer} has come out to see what the noise was, and has gone back in."]
NONE = ["None at all. The sheep would like to thank you for the exercise.", "None. {dog} has asked to see somebody else.", "None. {odd} has eaten the instructions."]
TOLD = ["{who} put all seven of the Far Field sheep in the pen in {n} seconds. {odd} is said to be considering its position.", "The sheep at Far Field were all penned in {n} seconds by {who} and {dog}. {dog} did the running.",
        "It took {who} {n} seconds to pen the sheep. {farmer} says that it can be done in less, but not who by."]


def _why_not(village):
    if not OPEN <= village.minute % DAY < SHUT or village.is_dark():
        return "it is dark, and a black and white dog is only half there"
    return ""


def is_open(village):
    return not _why_not(village)


def _farmer(village):
    return next((p for p in village.living() if p.job == "farmer"), None)


def flock(village):
    """Their names, which never change."""
    return random.Random(f"flock {village.seed}").sample(NAMES, FLOCK)


def dog(village):
    return random.Random(f"sheepdog {village.seed}").choice(DOGS)


def field(village):
    """Where everything is this morning: the pen, three trees, and the sheep."""
    dice = random.Random(f"field {village.seed} {village.minute // DAY}")
    pen, trees, sheep = dice.randint(62, HIGH - 62), [], []
    while len(trees) < 3:
        x, y, r = dice.randint(90, 255), dice.randint(40, HIGH - 40), dice.randint(11, 18)
        if all(math.hypot(x - a, y - b) > 68 for a, b, _ in trees):
            trees.append([x, y, r])
    while len(sheep) < FLOCK:
        x, y = dice.randint(75, 240), dice.randint(40, HIGH - 40)
        if all(math.hypot(x - a, y - b) > r + 16 for a, b, r in trees) and all(math.hypot(x - a, y - b) > 16 for a, b in sheep):
            sheep.append([x, y])
    return dict(pen=pen, trees=trees, flock=sheep, odd=dice.randrange(FLOCK))


def _book(village):
    return village.sheep or dict(day=-1, goes=0, best=0, seconds=0, record=0, days=0, rosettes={}, told=-99)


def rosette(penned, seconds):
    return next((colour for most, colour in ROSETTES if seconds <= most), "") if penned == FLOCK else ""


def finish(village, penned, seconds):
    """What the browser says happened. There is nobody to check, apart from the dog."""
    why = _why_not(village)
    if why:
        raise ValueError(why)
    if type(penned) is not int or not 0 <= penned <= FLOCK or type(seconds) is not int or not 1 <= seconds <= LIMIT:
        raise ValueError("somebody has lost count")
    day, book = village.minute // DAY, _book(village)
    today = book if book["day"] == day else dict(book, day=day, goes=0, best=0, seconds=0)
    better = (penned, -seconds) > (today["best"], -today["seconds"]) or not today["goes"]
    won, before = rosette(penned, seconds), rosette(today["best"], today["seconds"])
    rosettes = dict(book["rosettes"])
    if won and won != before and better:                # one a day, and it is always the best one
        rosettes[won] = rosettes.get(won, 0) + 1
        if before:
            rosettes[before] -= 1
    record = penned == FLOCK and (not book["record"] or seconds < book["record"])
    farmer, you = _farmer(village), village.people.get(village.you["id"]) if village.you else None
    names = dict(dog=dog(village), odd=flock(village)[field(village)["odd"]], farmer=farmer.first if farmer else "The farmer", n=words.NUMBERS[penned].capitalize())
    dice = random.Random(f"sheep said {village.seed} {day} {today['goes']} {penned}")
    said = dice.choice(ALL_IN if penned == FLOCK else NEARLY if penned == FLOCK - 1 else SOME if penned else NONE).format(**names)
    told = book["told"]
    if penned == FLOCK and not before:
        if farmer and you and farmer is not you:
            village.recall(farmer, you, 6, f"{you.first} got the sheep in")
        if day - told >= 6:
            told = day
            village.tell(dice.choice(TOLD).format(**dict(names, who=you.name if you else "a visitor", n=seconds)), "village", 4, [you] if you else [])
    village.sheep = dict(today, goes=today["goes"] + 1, days=book["days"] + (not today["goes"]), rosettes=rosettes, told=told, record=seconds if record else book["record"], **(dict(best=penned, seconds=seconds) if better else {}))
    return dict(said=said, rosette=won, record=record and book["record"] > 0)


def page(village):
    book, day, farmer = _book(village), village.minute // DAY, _farmer(village)
    today = book["day"] == day
    return dict(field(village), why=_why_not(village), names=flock(village), dog=dog(village), farmer=dict(id=farmer.id, name=farmer.name) if farmer else None, limit=LIMIT, rosettes=book["rosettes"], record=book["record"], days=book["days"],
                goes=book["goes"] if today else 0, best=book["best"] if today else 0, seconds=book["seconds"] if today else 0, wins=[list(r) for r in ROSETTES])
