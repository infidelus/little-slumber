"""
Crazy golf, round the back of the hall.

There are nine holes, and all of them are made out of the village. Somebody goes round with
you. They play each hole after you have, and it's written down here what they took, which
is decided by dice and by how good they are at it, and has nothing to do with how you did.

Where everything is, and what the ball does, is in web/golf.js. This is only the card.
"""
import random

from . import resident

HOLES = [("Mind the cat", 2), ("Round the church", 3), ("The duck pond", 3), ("The windmill", 3), ("Far Field, which slopes", 3), ("Over the bridge, and mind the sheep", 4), ("Home from the pub", 4), ("The beanpoles", 3), ("The molehill", 3)]
PAR, MOST = sum(par for _, par in HOLES), 8          # what a good round comes to, and when to pick the ball up and say no more about it
BEGIN = ["{who} has brought their own ball. It’s orange.", "{who} says that it’s only a bit of fun, and is doing some stretches.", "{who} has played this course before, and will tell you about it.", "{who} is keeping the score, because {who} always does."]
SAID = {
    -2: ["{who}: {n}. Nobody saw it, but {n}."],
    -1: ["{who} took {n}, off the wall, and is pretending that it was on purpose.", "{who} took {n}. There was a small dance."],
    0: ["{who} took {n}, which is what you’re supposed to take.", "{who} took {n}, and is satisfied with that."],
    1: ["{who} took {n}. The wind is being blamed. There isn’t any wind.", "{who} took {n}, and would like it known that the ball isn’t round."],
    2: ["{who} took {n}, and has gone quiet.", "{who} took {n}, one of which was only a practice."],
    3: ["{who} took {n}. The less said about it, the better.", "{who} took {n}, and has asked how many you took, twice."],
}
ENDS = {
    "won": ["You won, {a} to {b}. {who} says that it’s a silly game.", "You won, {a} to {b}. {who} wants to see the pencil."],
    "lost": ["{who} won, {b} to {a}, and is being very nice about it, which is worse.", "{who} won, {b} to {a}. It’s going to come up in conversation."],
    "drew": ["It’s {a} each. {who} says that a draw is a sort of win.", "It’s {a} each, and you’ve both had a lovely time."],
}


def current(village):
    game = (village.golf or {}).get("game")
    return game if game and not game["done"] else None


def start(village):
    if current(village):
        raise ValueError("you’re halfway round already")
    book = village.golf or dict(number=0, rounds=0, won=0, best=0, game=None)
    number = book["number"] + 1
    dice = random.Random(f"golf {village.seed} {number}")
    who = dice.choice([p for p in village.living() if p.age(village.today()) >= 8 and not p.guest and not p.you and not p.visiting])
    skill = 3 if "daring" in who.traits or "proud" in who.traits else 2 if "dreamy" in who.traits else 2.5
    theirs = [max(1, min(MOST, par + dice.choices((-1, 0, 1, 2, 3), (skill, 5, 5 - skill, 1.2, .5))[0])) for _, par in HOLES]
    village.golf = dict(book, number=number, game=dict(number=number, id=who.id, who=who.first, mine=[], theirs=theirs, done=False))
    return dice.choice(BEGIN).format(who=who.first)


def _so(sentence):
    return sentence[0].upper() + sentence[1:]


def hole(village, n, took):
    """You have finished one, in so many."""
    game = current(village)
    if not game:
        raise ValueError("nobody is playing at the moment")
    if type(n) is not int or n != len(game["mine"]):
        raise ValueError("that isn’t the hole that you’re on")
    if type(took) is not int or not 1 <= took <= MOST:
        raise ValueError("that isn’t a number that anybody could take")
    book = village.golf
    dice = random.Random(f"golf {village.seed} {game['number']} {n}")
    game["mine"].append(took)
    theirs, par = game["theirs"][n], HOLES[n][1]
    said = _so(dice.choice(SAID[max(-2, min(3, theirs - par))]).format(who=game["who"], n=theirs))
    if len(game["mine"]) < len(HOLES):
        return said
    a, b = sum(game["mine"]), sum(game["theirs"])
    how = "won" if a < b else "lost" if a > b else "drew"
    game["done"] = True
    first = not book["best"] or book["best"] > PAR
    book["rounds"], book["won"], book["best"] = book["rounds"] + 1, book["won"] + (how == "won"), min(a, book["best"] or a)
    if a <= PAR and first:
        me = resident.you(village) if village.you else None
        village.tell(f"{me.name if me else 'Somebody'} went round the crazy golf in {a}, with {village.people[game['id']].name} watching, and the card has been put up in the hall.", "village", 4, [village.people[game["id"]]] + ([me] if me else []))
    return f"{said} {dice.choice(ENDS[how]).format(who=game['who'], a=a, b=b)}"


def stop(village):
    if not current(village):
        raise ValueError("nobody is playing at the moment")
    village.golf["game"] = None
    return ""


def tally(village):
    book = village.golf or dict(rounds=0, best=0)
    return book["rounds"], bool(book["best"]) and book["best"] <= PAR


def page(village):
    book = village.golf or dict(rounds=0, won=0, best=0, game=None)
    game = book["game"]
    return dict(holes=[dict(name=name, par=par) for name, par in HOLES], par=PAR, most=MOST, rounds=book["rounds"], won=book["won"], best=book["best"], star=tally(village)[1],
                game=game and dict(who=game["who"], mine=game["mine"], theirs=game["theirs"][:len(game["mine"])], done=game["done"]))
