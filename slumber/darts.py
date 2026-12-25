"""
Darts in the pub. You both begin with 301, and take off whatever you score, three darts at a
time. The first to get to exactly nothing has won. If you go past it you are bust, and that go
does not count. In most places the last dart has to be a double. Not here: the kitchen shuts
at nine, and people have homes to go to.

The browser says where your dart went, and everything else is worked out here: what it scored,
and where theirs go. How well somebody throws depends on who they are, and sometimes on what
time it is. It uses dice of its own, so that nothing else depends on it.
"""
import math
import random

from . import dominoes, words

DAY = 1440
START, HAND = 301, 3
ROUND = (20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5)      # clockwise, from the top
BULL, OUTER, TREBLE, DOUBLE = 8, 18, (97, 109), (159, 171)       # how far out everything is, in millimetres or so
WALL = 240                     # the furthest that anybody has ever missed by
STEADY = (1, 0.75, 0.9, 1.2, 1.6, 2.1)                           # how much your hand wanders, after so many halves
MOST_GOES = 40                 # after which the landlord calls it a draw, and puts the towels on

GOOD = ["“Nice darts,” says {a}, not very loudly.", "{a} looks at your feet, to see whether they are behind the line. They are.", "“Beginner’s luck,” says {a}. It is always beginner’s luck.", "{a} claps with one hand, on a table."]
POOR = ["{a} moves a drink out of the way.", "“They’re all worth something,” says {a}. They are not.", "{a} studies the ceiling, and hums.", "“You’re warming up,” says {a}.", "Somebody moves a chair."]
BUST = ["Too many. You go back to {left}, and {a} is very nice about it.", "Bust. You are on {left} again. {a} has seen it happen to better people.", "That is more than you had left, so none of it counts. You still want {left}."]
MISSED = ["That one is in the wall. The landlord puts a ring round it, with the date.", "It hit the clock.", "It has gone behind the piano.", "The dog has moved."]
THEIR_BUST = ["{a} goes bust, and says something to the dart.", "{a} is bust, and would like to know who opened that door."]
THEIR_GOOD = ["{a} doesn’t say anything, and doesn’t say it very smugly.", "{a} fetches them out without looking at you.", "“They don’t always do that,” says {a}. They seem to."]
KINDLY = "{a} seems to have forgotten how to play, now that you are so far behind."
WON = ["You have won, and {a} says that it was the light.", "That is the game. {a} shakes your hand, and then the dart’s.", "You have won. {a} owes you a bag of crisps, and will be a while choosing."]
LOST = ["{a} has won. You owe a bag of crisps. Cheese and onion.", "That is that. {a} says that it was closer than it looked, which is a kind way to put it.", "{a} has won, and has rubbed your name off the slate very gently."]
DRAWN = "It has been {n} goes each, and the landlord has put a tea towel over the board. Nobody has won."
NEWS = ["{you} beat {a} at darts, in {n} darts. {a} is having the light looked at.", "{a} has lost to {you} at darts, and has asked to see the darts.", "It took {you} {n} darts to beat {a} in the pub. The clock was not hit."]
SAYINGS = {180: "One hundred and eighty! Somebody has gone to fetch somebody.", 140: "A hundred and forty. It has gone quiet.", 26: "Twenty-six. That is called bed and breakfast.", 45: "Forty-five. A bag of nuts.", 60: "Sixty.", 100: "A ton. Somebody has put down a sandwich to look.", 11: "Eleven. Legs.", 3: "Three, which is a start.", 1: "One. All three of them, for one."}
HALVES = ["That is better. Your hand has stopped it.", "Very nice, but it hasn’t helped.", "The board has moved a little to the left.", "There may be two boards. Aim between them.", "The landlord thinks that is enough, and so does the board."]


def score(x, y):
    """What a dart is worth, and what to call it. The middle of the board is 0, 0, and y goes down."""
    far = math.hypot(x, y)
    if far <= BULL:
        return 50, "the bull"
    if far <= OUTER:
        return 25, "25"
    if far > DOUBLE[1]:
        return 0, "nothing"
    number = ROUND[int((math.degrees(math.atan2(x, -y)) + 9) % 360 // 18)]
    if TREBLE[0] <= far <= TREBLE[1]:
        return number * 3, f"treble {number}"
    if far >= DOUBLE[0]:
        return number * 2, "double top" if number == 20 else f"double {number}"
    return number, str(number)


def spot(number, far):
    """The middle of something, for aiming at."""
    turn = math.radians(ROUND.index(number) * 18)
    return math.sin(turn) * far, -math.cos(turn) * far


def _stolen(village):
    return any(c["status"] == "open" and "dartboard" in c["item"] for c in village.cases[-1:])


def _why_not(village):
    if _stolen(village):
        return "somebody has stolen the dartboard. There is a very clean circle on the wall"
    return dominoes._why_not(village)


def current(village):
    """The game that is on, if there is one. It will wait for you."""
    game = (village.darts or {}).get("game")
    return game if game and (village.people[game["who"]].alive or game["done"]) else None


def _spread(village, person):
    """How far from where they were aiming it usually goes."""
    evening, traits = village.minute % DAY >= 18 * 60, person.traits
    wide = 12 if person.hobby == "darts" else 21
    wide += 6 * ("dreamy" in traits) + 5 * ("early" in traits and evening) - 3 * ("nightowl" in traits and evening) - 2 * ("tidy" in traits) + 2 * ("proud" in traits)
    return max(9, wide)


def _aim(person, left):
    """What somebody goes for, with this much to get."""
    if "dreamy" in person.traits and left >= 50:
        return 0, 0
    if left > 60 or left > 40 and "daring" in person.traits:
        return spot(20, 103) if person.hobby == "darts" or "daring" in person.traits else spot(19 if "tidy" in person.traits else 20, 135)
    if left > 40:
        return spot(20, 135)
    if left <= 20:
        return spot(left, 135)
    if left % 2 == 0 and person.hobby == "darts":
        return spot(left // 2, 165)
    return spot(max(1, left - 20) if left - 20 > 10 else 20, 135)


def _their_go(village, game):
    """Three darts, or fewer if that is all it takes."""
    person, before, darts = village.people[game["who"]], game["left"][1], []
    dice, wide, left = random.Random(f"darts {village.seed} {game['number']} {game['n']}"), _spread(village, person), before
    kindly = "kind" in person.traits and before <= 40 and game["left"][0] >= before + 35
    for _ in range(HAND):
        x, y = (0, -205) if kindly else _aim(person, left)
        x, y = round(dice.gauss(x, wide)), round(dice.gauss(y, wide))
        got, name = score(x, y)
        darts.append([x, y, name])
        left -= got
        if left <= 0:
            break
    bust, made = left < 0, before - left
    game["left"][1] = before if bust else left
    game["theirs"], game["bust"][1] = darts, bust
    if bust:
        return dice.choice(THEIR_BUST).format(a=person.first)
    said = f"{person.first} scores {made or 'nothing'}, and wants {left}." if left else ""
    if kindly:
        said += " " + KINDLY.format(a=person.first)
    elif made >= 45 and left:
        said += " " + dice.choice(THEIR_GOOD).format(a=person.first)
    return said


def start(village, who=None):
    """Somebody chalks up. You throw first, because you are company."""
    if current(village) and not current(village)["done"]:
        raise ValueError("there is a game on already")
    why, there = _why_not(village), dominoes.here(village)
    if why:
        raise ValueError(why)
    person = there[0] if who is None else next((p for p in there if p.id == who), None)
    if not person:
        raise ValueError("they have gone home")
    book = village.darts or dict(number=0, won=0, lost=0, best=0, told=-99, game=None)
    game = dict(number=book["number"] + 1, who=person.id, left=[START, START], hand=[], last=[], theirs=[], bust=[False, False], n=0, goes=0, halves=0, done=False, won="", said="")
    village.darts = dict(book, number=game["number"], game=game)
    game["said"] = f"{person.first} has wiped the slate, and says that you can go first."
    return dict(said=game["said"])


def _playing(village):
    game = current(village)
    if not game or game["done"]:
        raise ValueError("there is no game on")
    if _stolen(village):
        raise ValueError(_why_not(village))
    return game


def throw(village, n, x, y):
    """One dart. After the third, or if you are bust, it is their go."""
    game = _playing(village)
    if type(n) is not int or n != game["n"]:
        raise ValueError("that dart has been thrown already")
    if any(type(v) is not int for v in (x, y)) or math.hypot(x, y) > WALL * 1.5:
        raise ValueError("that dart has left the building")
    person, dice = village.people[game["who"]], random.Random(f"dart {village.seed} {game['number']} {n}")
    got, name = score(x, y)
    if not game["hand"]:
        game["theirs"], game["bust"] = [], [False, False]
    game["n"] += 1
    game["hand"].append([x, y, name, got])
    made, before = sum(d[3] for d in game["hand"]), game["left"][0]
    left = before - made
    if left > 0 and len(game["hand"]) < HAND:
        game["said"] = (dice.choice(MISSED) if math.hypot(x, y) > DOUBLE[1] + 25 else f"{name[0].upper()}{name[1:]}." + (" That is outside the wire." if not got else "")) + f" You want {left}."
        return _after(game)
    game["last"], game["hand"] = game["hand"], []
    if left < 0:
        game["bust"][0] = True
        said = dice.choice(BUST).format(a=person.first, left=before)
    else:
        game["left"][0] = left
        said = SAYINGS.get(made, f"You score {made or 'nothing'}.")
        if left and (made >= 50 or made < 9 and len(game["last"]) == HAND):
            said += " " + dice.choice(GOOD if made >= 50 else POOR).format(a=person.first)
        if left:
            said += f" You want {left}."
    if not left:
        return _finish(village, game, "you", dice)
    yours, said = said, f"{said} {_their_go(village, game)}".strip()
    game["goes"] += 1
    if not game["left"][1]:
        return dict(_finish(village, game, "them", dice, said), yours=yours)
    if game["goes"] >= MOST_GOES:
        game["done"], game["said"] = True, DRAWN.format(n=MOST_GOES)
        return _after(game)
    game["said"] = said
    return dict(_after(game), yours=yours)


def _after(game):
    return dict(said=game["said"])


def _finish(village, game, who, dice, said=""):
    book, person, you = village.darts, village.people[game["who"]], village.people.get(village.you["id"]) if village.you else None
    game.update(done=True, won=who)
    game["said"] = f"{said} {dice.choice(WON if who == 'you' else LOST).format(a=person.first)}".strip()
    book["won" if who == "you" else "lost"] += 1
    if who == "you":
        book["best"] = min(book["best"] or game["n"], game["n"])
        day = village.minute // DAY
        if day - book["told"] >= 6:
            book["told"] = day
            village.tell(dice.choice(NEWS).format(you=you.name if you else "A visitor", a=person.name, n=game["n"]), "sport", 3, [person] + ([you] if you else []))
    if you:
        village.recall(person, you, 5, f"{you.first} played darts with {person.first}")
    return _after(game)


def half(village):
    """Half a pint. The first one helps."""
    game = _playing(village)
    if game["halves"] >= len(STEADY) - 1:
        raise ValueError("the landlord has seen how you throw, and has put the kettle on instead")
    game["halves"] += 1
    return dict(said=HALVES[game["halves"] - 1])


def stop(village):
    """Put the darts back in the glass."""
    game = _playing(village)
    person = village.people[game["who"]]
    village.darts["game"] = None
    return dict(said=f"{person.first} says that it was only a friendly, and rubs out the slate.")


def page(village):
    book, game = village.darts or dict(won=0, lost=0, best=0), current(village)
    found = dict(won=book["won"], lost=book["lost"], best=book["best"], game=None, why="", there=[], stolen=_stolen(village))
    if game:
        person = village.people[game["who"]]
        found["game"] = dict({k: game[k] for k in ("number", "left", "hand", "last", "theirs", "bust", "n", "halves", "done", "won", "said")}, who=dict(id=person.id, name=person.name, first=person.first), wobble=STEADY[game["halves"]], more=game["halves"] < len(STEADY) - 1)
    if not game or game["done"]:
        found["why"] = _why_not(village)
        found["there"] = [dict(id=p.id, name=p.name, how="has brought their own darts" if p.hobby == "darts" else "is using the pub’s darts") for p in dominoes.here(village)] if not found["why"] else []
    return found
