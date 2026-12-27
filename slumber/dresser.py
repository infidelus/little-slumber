"""
Two photographs of the same dresser, and five things that are different.

Somebody in the village took one before they had a visitor, and one after, and
would like to know what has been going on. There are fourteen things on two
shelves. Something may have been turned round, or swapped for one like it, or
there may be fewer apples in the bowl, or it may have gone altogether.

This decides what is on the shelves and what has changed. Drawing it is up to
web/dresser.js, which has to be told about everything in both of the pictures, so
the answers are there for anybody who would sooner read them than look.
"""
import random

from . import resident

SLOTS, CHANGES, SPARE, STAR = 14, 5, 4, 3            # things on the shelves, how many are different, how many times you may be wrong, and pairs for a gold star
LIGHT, DARK = (0, 3, 5), (1, 2, 4)                   # colours. A different one is always from the other list, so that it doesn't depend on telling red from green

# What there is, and what can be different about it: which way round it is, the colour, and how many of something there are.
THINGS = {
    "jug": ("jug", True, True, 1), "teapot": ("teapot", True, True, 1), "clock": ("clock", False, False, 4), "candle": ("candle", False, False, 3),
    "books": ("books", True, False, 4), "frame": ("photograph", False, False, 4), "plant": ("geranium", False, True, 4), "lamp": ("lamp", False, True, 2),
    "tin": ("biscuit tin", False, True, 3), "owl": ("china owl", True, True, 1), "boat": ("model boat", True, True, 1), "bowl": ("bowl of apples", False, True, 4),
    "vase": ("vase", False, True, 3), "cup": ("cup", True, True, 1), "dog": ("china dog", True, False, 1), "wireless": ("wireless", True, True, 1),
    "bell": ("little bell", False, True, 1), "hat": ("hat", True, True, 1),
}
TURNED = ["The {it} has been turned round.", "The {it} was facing the other way.", "Somebody has moved the {it}, and put it back wrong."]
SWAPPED = ["That isn’t the same {it}. It’s a different colour.", "It’s another {it} altogether.", "Somebody has swapped the {it}, and hoped."]
GONE = ["There was a {it}, and now there isn’t.", "The {it} has gone.", "Somebody has gone home with the {it}."]
COME = ["There wasn’t a {it} before.", "Somebody has left a {it} behind."]
FEWER = {"clock": "The clock says something else.", "candle": "The candle has burnt down.", "books": "Somebody has borrowed a book.", "frame": "It’s a different picture in the frame.", "plant": "Somebody has been picking the geranium.",
         "lamp": "Somebody has turned the lamp off.", "tin": "It’s a different biscuit tin. That usually means that the first one is empty.", "bowl": "Somebody has had an apple.", "vase": "There were more flowers in the vase."}
MORE = dict(FEWER, candle="It’s a new candle.", books="Somebody has brought a book back.", plant="The geranium has come out.", lamp="Somebody has turned the lamp on.", bowl="There are more apples than there were.", vase="Somebody has brought flowers.")
NOTHING = ["That’s the same in both of them.", "No, that’s always been like that.", "Nobody has touched that. You can tell from the dust."]
ALL = ["That’s all five. {who} says that it was like that already.", "That’s all five. {who} has been asked, and has gone red.", "That’s all five. {whose} says thank you, and is going to have a word.", "That’s all five. {who} was only trying to help."]
GIVEN_UP = "{whose} has put the photographs away. There’s a ring round what you missed."


def _new_thing(kind, dice):
    _, turns, coloured, many = THINGS[kind]
    return [kind, dice.randrange(6) if coloured else 0, dice.choice((-1, 1)) if turns else 1, dice.randint(1, many)]


def _change(thing, dice):
    """A thing, after somebody has been at it, and what to say about it."""
    kind, colour, way, n = thing
    it, turns, coloured, many = THINGS[kind]
    how = dice.choice(["turn"] * turns + ["colour"] * coloured + ["many"] * 2 * (many > 1))
    if how == "turn":
        return [kind, colour, -way, n], dice.choice(TURNED).format(it=it)
    if how == "colour":
        return [kind, dice.choice(LIGHT if colour in DARK else DARK), way, n], dice.choice(SWAPPED).format(it=it)
    now = dice.choice([m for m in range(1, many + 1) if m != n])
    return [kind, colour, way, now], (FEWER if now < n else MORE)[kind]


def current(village):
    game = (village.dresser or {}).get("game")
    return game if game and not game["done"] else None


def start(village):
    if current(village):
        raise ValueError("you have two photographs already")
    book = village.dresser or dict(number=0, won=0, lost=0, game=None)
    number, today = book["number"] + 1, village.today()
    dice = random.Random(f"dresser {village.seed} {number}")
    people = [p for p in village.living() if p.age(today) >= 6 and not p.guest and not p.you and not p.visiting]
    whose = dice.choice([p for p in people if village.is_adult(p)])
    who = dice.choice([p for p in people if p.home != whose.home])
    before = [_new_thing(kind, dice) for kind in dice.sample(sorted(THINGS), SLOTS)]
    after, said = [list(thing) for thing in before], {}
    for turn, slot in enumerate(dice.sample(range(SLOTS), CHANGES)):
        it = THINGS[before[slot][0]][0]
        if turn == 0 and dice.random() < .7:                     # at most one of them has come or gone, because that's the easy one
            coming = dice.random() < .4
            said[str(slot)] = dice.choice(COME if coming else GONE).format(it=it)
            (before if coming else after)[slot] = None
        else:
            after[slot], said[str(slot)] = _change(before[slot], dice)
    village.dresser = dict(book, number=number, game=dict(number=number, whose=whose.first, who=who.first, before=before, after=after, said=said, found=[], wrong=[], done=False, won=False))
    return ""


def point(village, slot):
    """There! Is it different?"""
    game = current(village)
    if not game:
        raise ValueError("there aren’t any photographs to look at")
    if type(slot) is not int or not 0 <= slot < SLOTS:
        raise ValueError("that isn’t on the dresser")
    if slot in game["found"] or slot in game["wrong"]:
        raise ValueError("you’ve had that one")
    book, dice = village.dresser, random.Random(f"pointed {village.seed} {game['number']} {slot}")
    if str(slot) not in game["said"]:
        game["wrong"].append(slot)
        if len(game["wrong"]) < SPARE:
            return dice.choice(NOTHING)
        game["done"], book["lost"] = True, book["lost"] + 1
        return GIVEN_UP.format(whose=game["whose"])
    game["found"].append(slot)
    said = game["said"][str(slot)]
    if len(game["found"]) < CHANGES:
        return said
    game["done"], game["won"], book["won"] = True, True, book["won"] + 1
    if book["won"] == STAR:
        me = resident.you(village) if village.you else None
        village.tell(f"{me.name if me else 'Somebody'} can now tell at a glance if anybody has touched anything, and is not being asked round so often.", "village", 3, [me] if me else [])
    return f"{said} {dice.choice(ALL).format(whose=game['whose'], who=game['who'])}"


def stop(village):
    if not current(village):
        raise ValueError("there aren’t any photographs to put away")
    village.dresser["game"] = None
    return ""


def tally(village):
    won = village.dresser["won"] if village.dresser else 0
    return won, won >= STAR


def page(village):
    book = village.dresser or dict(won=0, lost=0, game=None)
    game = book["game"]
    return dict(won=book["won"], lost=book["lost"], need=STAR, star=book["won"] >= STAR, many=CHANGES, spare=SPARE, names={kind: it for kind, (it, *_) in THINGS.items()},
                game=game and dict(whose=game["whose"], who=game["who"], before=game["before"], after=game["after"], found=game["found"], wrong=game["wrong"], done=game["done"], won=game["won"],
                                   told=[game["said"][str(slot)] for slot in game["found"]], missed=[int(slot) for slot in game["said"] if int(slot) not in game["found"]] if game["done"] else []))
