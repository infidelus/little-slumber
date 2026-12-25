"""
The hall roof, which leaks.

When it rains, it comes in at the same places, and each of those drips keeps time in its own
way. There are eight things in the kitchen to put underneath, and each of them makes a
different note, with the big ones lower than the small ones. If the right one is under every
drip then the roof plays a tune, and somebody always says that it ought to be on the wireless.

The tune is a different one on every wet day, until it has played them all. Carols are kept
for December. It uses dice of its own.
"""
import random

DAY = 1440
OPEN, SHUT = 8 * 60, 22 * 60
WET = ("drizzle", "rain", "storm")
POTS = ["the tin bath", "the bucket", "the jam pan", "the saucepan", "the kettle", "the milk jug", "the mug", "the egg cup"]      # from low to high; leaks.js draws them
BEATS = 16
# Which pot each beat falls into, counting the tin bath as 0. The dots are for when nothing drips. All of them were written a very long time ago.
TUNES = {
    "mice": ("Three Blind Mice", "321.321.54435443"), "jacques": ("Frère Jacques", "12311231345.345."), "twinkle": ("Twinkle, Twinkle, Little Star", "1155665.4433221."),
    "london": ("London’s Burning", "2255225566776677"), "oranges": ("Oranges and Lemons", "53531...2342531."), "lamb": ("Mary Had a Little Lamb", "3212333.222.355."),
    "joy": ("the Ode to Joy", "334554321123322."), "wenceslas": ("Good King Wenceslas", "4445441.21234.4."), "jingle": ("Jingle Bells", "333.333.35123..."),
}
CAROLS = ("wenceslas", "jingle")
RIGHT = ["The roof is playing {tune}. {who} has taken off {their} hat.", "That’s {tune}, and it’s in time. {who} is conducting, with a mop.", "It’s {tune}! {who} would like nobody to mend the roof."]
WRONG = ["“It isn’t {pot},” says {who}, listening with one eye shut. “That one’s wrong.”", "{who} winces whenever anything lands in {pot}.", "“I know how it goes,” says {who}, “and it doesn’t go like {pot}.”"]
NOT_YET = ["“There’s nothing wrong so far,” says {who}. “There just isn’t enough of it.”", "“Go on,” says {who}. “I nearly know it.”"]
TOLD = ["The hall roof played {tune} all afternoon, and there was a collection for not mending it.", "{who} has got a tune out of the hall roof, with the washing-up. It was {tune}.", "People stood in the hall with their coats on to hear the roof play {tune}. Some of them got wet, and said that it was worth it."]


def _why_not(village):
    if village.sky() not in WET:
        return "it isn’t raining, and the roof is perfectly all right when it isn’t raining"
    if not OPEN <= village.minute % DAY < SHUT:
        return "the hall is locked up for the night, and whatever it is playing, it is playing to itself"
    return ""


def is_open(village):
    return not _why_not(village)


def _now(village):
    """Today's leaks. This changes nothing: they are only written down when you move something."""
    book, day, today = village.roof or dict(day=-1, heard=[], told=-99), village.minute // DAY, village.today()
    if book["day"] == day:
        return book
    may = [k for k in TUNES if k not in CAROLS or today.month == 12]
    fresh = [k for k in may if k not in book["heard"]] or may
    dice = random.Random(f"leaks {village.seed} {day}")
    tune = dice.choice([k for k in fresh if k in CAROLS] or fresh)
    drips = sorted(set(TUNES[tune][1]) - {"."})
    dice.shuffle(drips)
    return dict(day=day, tune=tune, drips=[int(n) for n in drips], under=[-1] * len(drips), done=False, asked=0, heard=book["heard"], told=book["told"])


def _somebody(village, now):
    """Whoever is in the hall, or somebody who has only come in to get dry."""
    here = [p for p in sorted(village.living(), key=lambda p: p.id) if p.age(village.today()) >= 6 and not p.you]
    return random.Random(f"dry {village.seed} {now['day']}").choice([p for p in here if p.place == "hall"] or here)


def _beats(now, at):
    """When this one drips, as numbers from 0 to 15."""
    return [n for n, note in enumerate(TUNES[now["tune"]][1]) if note == str(now["drips"][at])]


def put(village, pot, at):
    """Put something under a drip. If it was somewhere else, whatever was here goes back there."""
    why = _why_not(village)
    if why:
        raise ValueError(why)
    now = _now(village)
    if type(pot) is not int or not -1 <= pot < len(POTS) or type(at) is not int or not 0 <= at < len(now["drips"]):
        raise ValueError("there is nothing there but the floor")
    if now["done"]:
        raise ValueError("don’t touch it. It’s perfect")
    under = list(now["under"])
    if pot >= 0 and pot in under:
        under[under.index(pot)] = under[at]
    under[at] = pot
    village.roof = now = dict(now, under=under)
    if under != now["drips"]:
        return ""
    now.update(done=True, heard=now["heard"] + ([now["tune"]] if now["tune"] not in now["heard"] else []))
    who, name, you = _somebody(village, now), TUNES[now["tune"]][0], village.people.get(village.you["id"]) if village.you else None
    who.mood += 6
    dice = random.Random(f"drip {village.seed} {now['day']}")
    if now["day"] - now["told"] >= 5:
        now["told"] = now["day"]
        village.tell(dice.choice(TOLD).format(tune=name, who=you.name if you else "Somebody"), "village", 4, [you] if you else [])
    return dice.choice(RIGHT).format(tune=name, who=who.first, their=who.their)


def ask(village):
    """Somebody with a good ear will tell you about one of them."""
    why = _why_not(village)
    if why:
        raise ValueError(why)
    now = _now(village)
    if now["done"]:
        raise ValueError("there is nothing to ask. It’s perfect")
    who, wrong = _somebody(village, now), [pot for pot, right in zip(now["under"], now["drips"]) if pot not in (-1, right)]
    village.roof = now = dict(now, asked=now["asked"] + 1)
    lines = WRONG if wrong else NOT_YET
    return lines[now["asked"] % len(lines)].format(who=who.first, pot=POTS[wrong[now["asked"] % len(wrong)]] if wrong else "")


def page(village):
    why, book = _why_not(village), village.roof
    found = dict(why=why, pots=POTS, heard=[TUNES[k][0] for k in (book["heard"] if book else [])], of=len(TUNES))
    if why:
        return found
    now, who = _now(village), None
    who = _somebody(village, now)
    return dict(found, tune=TUNES[now["tune"]][0], line=[-1 if n == "." else int(n) for n in TUNES[now["tune"]][1]], drips=[_beats(now, n) for n in range(len(now["drips"]))], under=now["under"], done=now["done"],
                who=dict(id=who.id, name=who.name, first=who.first, coat=who.coat, hat=who.hat, height=who.height, age=who.age(village.today())), heavy=village.sky() != "drizzle")
