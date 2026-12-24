"""
The stalls at the Village Fete, on the second Saturday in July or thereabouts.

There is a cake to guess the weight of, a coconut shy, and a dog show, which
you have been asked to judge, because nobody who lives here would dare.

The fete uses dice of its own, so that nothing else depends on it.
"""
import math
import random

from . import words

DAY = 1440
OPENS, PRIZES, SHUTS = 12 * 60, 16 * 60, 16 * 60 + 30
REMEMBERED = 7                 # days for which the results can still be looked up
COCONUTS = 5


def _dice(village, *what):
    return random.Random(f"fete {village.seed} {village.today().year} {what}")


def _you(village, start=True):
    """Your name if you live here, and otherwise whatever they can remember of you."""
    return village.people[village.you["id"]].name if village.you else "A visitor in a borrowed hat" if start else "a visitor in a borrowed hat"


def is_today(village):
    return any(e["key"] == "fete" for e in village.events)


def is_open(village):
    return is_today(village) and OPENS <= village.minute % DAY < SHUTS


def _judging(village):
    return is_today(village) and OPENS <= village.minute % DAY < PRIZES


def weigh(ounces):
    """In pounds and ounces, as cakes are."""
    pounds, ounces = divmod(round(ounces), 16)
    return " ".join([f"{pounds} lb"] * bool(pounds) + [f"{ounces} oz"] * bool(ounces or not pounds))


def current(village):
    """This year's stalls, set out the first time that anybody looks."""
    if not is_today(village):
        old = village.fete
        return old if old and 0 <= village.minute // DAY - old["day"] <= REMEMBERED else None
    day = village.minute // DAY
    if not village.fete or village.fete["day"] != day:
        village.fete = _set_out(village, day)
    return village.fete


def _set_out(village, day):
    dice = _dice(village, "stalls")
    adults = [p for p in village.living() if village.is_adult(p) and not p.guest and not p.you]
    baker = next((p for p in adults if p.job == "baker"), None) or (dice.choice(adults) if adults else None)
    kind = dice.choice(list(words.FETE_CAKES))
    size = round(dice.uniform(0.75, 1.6), 2)
    weight = round(words.FETE_CAKES[kind][1] * size)
    book, used, said = [], {weight}, set()
    entrants = [p for p in adults if p is not baker and any(t in words.CAKE_GUESSERS for t in p.traits)]
    for p in dice.sample(entrants, min(7, len(entrants))):
        traits = [t for t in p.traits if t in words.CAKE_GUESSERS]
        trait = dice.choice([t for t in traits if t not in said] or traits)
        said.add(trait)
        lean, spread, _ = words.CAKE_GUESSERS[trait]
        guess = max(5, round(weight * math.exp(dice.gauss(lean, spread))))
        while guess in used:       # nobody is exactly right, and no two are the same
            guess += 1
        used.add(guess)
        book.append(dict(id=p.id, guess=guess, trait=trait))
    owners = [p for p in village.living() if p.dog and not p.guest and not p.you]
    owners = dice.sample(owners, min(6, len(owners)))
    turns = dice.sample(words.DOG_TURNS, len(owners))
    others = [p for p in adults if p is not baker]
    return dict(day=day, done=False, cake=dict(kind=kind, size=size, weight=weight, baker=baker.id if baker else "", book=book, yours=None, winner=None),
                dogs=[dict(id=p.id, dog=p.dog, turn=t) for p, t in zip(owners, turns)], prizes={},
                shy=dict(keeper=dice.choice(others).id if others else "", glued=dice.randrange(COCONUTS), goes=0, best=0, told=False))


def watch(village):
    """Called every ten minutes. At four o'clock somebody taps the microphone."""
    if is_today(village) and village.minute % DAY >= PRIZES and not current(village)["done"]:
        _prizes(village, village.fete)


# ---- the cake ------------------------------------------------------------------------------
def guess(village, pounds, ounces):
    if not _judging(village):
        raise ValueError("the book is closed")
    if type(pounds) is not int or type(ounces) is not int or not (0 <= pounds <= 20 and 0 <= ounces <= 15) or not pounds + ounces:
        raise ValueError("that is not a weight that a cake can be")
    cake = current(village)["cake"]
    if cake["yours"] is not None:
        raise ValueError("it is one guess each")
    cake["yours"] = pounds * 16 + ounces
    return f"{weigh(cake['yours'])}, in ink. The winner is announced at four o'clock."


def _cake_prize(village, cake):
    entries = [(abs(g["guess"] - cake["weight"]), 1, g["id"]) for g in cake["book"] if village.people[g["id"]].alive]
    if cake["yours"] is not None:
        entries.append((abs(cake["yours"] - cake["weight"]), 0, "you"))
    if not entries:
        return
    off, _, who = min(entries)
    cake["winner"] = who
    heavy = weigh(cake["weight"])
    if who == "you":
        village.tell(f"{_you(village)} won the cake at the fete, which weighed {heavy}" + (", exactly as guessed. There are calls for an inquiry." if not off else f". The guess was {weigh(off)} out."), "fete", 7)
    else:
        winner = village.people[who]
        winner.mood = min(100, winner.mood + 12)
        village.tell(f"{winner.name} won the cake at the fete by guessing its weight to within {weigh(off)}. It weighed {heavy}, and now weighs a good deal less.", "fete", 6, [winner])


# ---- the dogs -------------------------------------------------------------------------------
def award(village, prize, who):
    fete = current(village) if _judging(village) else None
    if not fete or fete["done"]:
        raise ValueError("the dogs have gone home")
    if prize not in words.DOG_PRIZES or not any(d["id"] == who for d in fete["dogs"]):
        raise ValueError("there is no such dog")
    if prize in fete["prizes"]:
        raise ValueError("the judge's decision is final, and you have made it")
    fete["prizes"][prize] = who
    owner = village.people[who]
    owner.mood = min(100, owner.mood + 8)
    dog, wins = _dog(fete, who), sum(w == who for w in fete["prizes"].values())
    if len(fete["prizes"]) == len(words.DOG_PRIZES):
        _show_ends(village, fete, "you")
    return (words.DOG_AGAIN if wins > 1 else words.DOG_WINS)[len(fete["prizes"]) - 1].format(dog=dog, owner=owner.first)


def _dog(fete, who):
    return next(d["dog"] for d in fete["dogs"] if d["id"] == who)


def _show_ends(village, fete, judge):
    prizes = fete["prizes"]
    if not prizes:
        return
    by = _you(village, False) if judge == "you" else "the vicar"
    if len(set(prizes.values())) == 1 and len(prizes) > 1:
        owner = village.people[next(iter(prizes.values()))]
        text = f"{owner.name}\u2019s dog {_dog(fete, owner.id)} won every prize in the dog show, judged by {by}, and is now impossible to live with."
    else:
        text = f"The dog show was judged by {by}. " + ". ".join(f"{words.DOG_PRIZES[key][0]}: {_dog(fete, who)}, with {village.people[who].name}" for key, who in prizes.items()) + "."
    village.tell(text, "fete", 6, [village.people[w] for w in dict.fromkeys(prizes.values())])
    # There is always somebody who minds.
    sore = [village.people[d["id"]] for d in fete["dogs"] if d["id"] not in prizes.values()]
    sore = [p for p in sore if p.alive and {"proud", "grumpy", "honest"} & set(p.traits)][:2]
    best = village.people[list(prizes.values())[-1]]
    for p in sore:
        p.mood = max(-100, p.mood - 8)
        if not village.related(p, best):
            village.recall(p, best, -9, f"{best.first}'s dog beat {_dog(fete, p.id)} at the fete")
    if sore:
        village.tell(f"{sore[0].name} has told {_dog(fete, sore[0].id)} that it was fixed.", "fete", 4, [sore[0]])


def _prizes(village, fete):
    fete["done"] = True
    _cake_prize(village, fete["cake"])
    if len(fete["prizes"]) < len(words.DOG_PRIZES) and fete["dogs"]:
        # You had better things to do, so the vicar was sent for, and finished it off.
        dice, yours = _dice(village, "vicar"), bool(fete["prizes"])
        for key in words.DOG_PRIZES:
            fete["prizes"].setdefault(key, dice.choice(fete["dogs"])["id"])
        _show_ends(village, fete, "you" if yours else "vicar")


# ---- the coconuts ----------------------------------------------------------------------------
def shy(village, hits):
    if not is_open(village):
        raise ValueError("the coconuts have been put away")
    if type(hits) is not int or not 0 <= hits < COCONUTS:       # one of them is glued on
        raise ValueError("nobody saw that")
    stall = current(village)["shy"]
    keeper = village.people.get(stall["keeper"])
    stall["goes"] += 1
    stall["best"] = max(stall["best"], hits)
    if hits >= 3 and not stall["told"]:
        stall["told"] = True
        village.tell(f"{_you(village)} knocked down {hits} coconuts at the fete, and has to carry them home." + (f" {keeper.name} says that one of them was a loan." if keeper else ""), "fete", 5, [keeper] if keeper else ())
    return words.SHY_SAYS[hits]


def page(village):
    fete = current(village)
    if not fete:
        return dict(on=False)
    cake, people = fete["cake"], village.people
    named = lambda who: dict(id=who, name=people[who].name) if who in people else None
    return dict(on=True, today=is_today(village), open=is_open(village), judging=_judging(village) and not fete["done"], early=is_today(village) and village.minute % DAY < OPENS, done=fete["done"],
                cake=dict(kind=cake["kind"], name=words.FETE_CAKES[cake["kind"]][0], size=cake["size"], baker=named(cake["baker"]),
                          book=[dict(named(g["id"]), guess=weigh(g["guess"]), text=words.CAKE_GUESSERS[g["trait"]][2]) for g in cake["book"]],
                          yours=weigh(cake["yours"]) if cake["yours"] is not None else "",
                          weight=weigh(cake["weight"]) if fete["done"] else "", winner="you" if cake["winner"] == "you" else named(cake["winner"])),
                dogs=[dict(named(d["id"]), dog=d["dog"], turn=d["turn"].format(dog=d["dog"], owner=people[d["id"]].first)) for d in fete["dogs"]],
                prizes=[dict(key=key, name=name, about=about, dog=_dog(fete, fete["prizes"][key]) if key in fete["prizes"] else "", won=named(fete["prizes"].get(key))) for key, (name, about) in words.DOG_PRIZES.items()],
                shy=dict(keeper=named(fete["shy"]["keeper"]), glued=fete["shy"]["glued"], best=fete["shy"]["best"], goes=fete["shy"]["goes"]))
